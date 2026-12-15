# Chapter 7 — Remote Sensing Licensing (RSSSA)

> **Recommended background.** Chapter 1 (who regulates what in Canada), Chapter 5 (the ISED licence and its calendar) and Chapter 12 (the disposal numbers an RSSSA application quotes). *Optical Payloads* (P1) owns the imager design; this chapter uses its resolution and aperture only as an application must state them. O1 Chapter 19 §19.4.1 summarises the RSSSA's end-of-life duties for the operations team.

A Canadian Earth-observation satellite needs a second licence that has nothing to do with radio. The *Remote Sensing Space Systems Act* (RSSSA) of 2005 makes it an offence to operate a remote sensing space system without a licence from the Minister of Foreign Affairs, and it reaches Canadian operators wherever their satellites and ground stations are. The Act exists to protect Canada's national security, its foreign policy and its international obligations, and it does so by controlling who may command the satellite, who may receive its raw data, and what happens to both when the mission ends. For an engineer, it turns into three plans (system disposal, command protection, data protection), a set of design review reports, a precise statement of what the sensor can resolve, and a reporting calendar that runs from the preliminary design review to the disposal of the last raw image.

This chapter works through the Act, its Regulations (SOR/2007-66) and Global Affairs Canada's (GAC) application guide: who needs a licence, what the application contains, what the licence conditions require in operations, and how a system with ground stations in other countries is handled. It closes with the United States' tiered regime for comparison. The EOSAT-1 worked examples compute the resolution statement the Regulations ask for, sketch the data protection plan for five stations in four jurisdictions, and estimate how much of each day EOSAT-1 spends able to image Canada and its neighbour.

Every regulatory statement is dated to 1 December 2026; the Act and the Regulations are cited as current to 12 November 2026 on the Justice Laws website, and the guide as Version 2.1 of 16 October 2023 (page modified 26 January 2026). This chapter is an engineering guide and is not legal advice. Whether a particular system needs a licence, and on what conditions, is decided by GAC.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Determine whether a system needs an RSSSA operating licence, which activities are controlled, and how the Act reaches Canadians and Canadian corporations abroad
2. Assemble an RSSSA application: the system disposal, command protection and data protection plans; the design review reports; the ground segment information; the System Participant agreements; and the reliability status of the contact person
3. Compute and state the spatial resolution, swath and related sensor figures that Schedule 1 asks for, with the method of calculation
4. Explain the licence conditions and ministerial powers (interruption of service, priority access, disposal-plan review, reporting) and their effect on operations
5. Compare the Canadian regime with the US Department of Commerce's tiered licensing under 15 CFR Part 960

---

## 7.1 Purpose and scope of the RSSSA

The RSSSA applies to remote sensing space systems, which section 2 defines as one or more remote sensing satellites together with the mission control centre and other facilities used to operate them, and the facilities used to receive, store, process or distribute the raw data they produce. The receiving and processing facilities remain part of the system after the satellites stop operating [CA-RSSSA s. 2]. The definition matters because it extends the licence from the satellite to the ground: a team's archive server is part of the licensed system for as long as it holds raw data.

The Act is administered by GAC, which consults the Department of National Defence, Public Safety Canada, ISED and the Canadian Space Agency on applications [GAC-SPACE]. The Act requires an independent review from time to time, with reports tabled in Parliament within five years of its coming into force and every five years after [CA-RSSSA s. 45.1]; the most recent independent review was carried out in 2022 [GAC-SPACE]. The guide notes that its multi-stage application route depends on an eligibility threshold that is under review and not yet published (Section 7.3.1), so the regime should be expected to change during a project's life.

*[Source: CA-RSSSA ss. 2, 45.1 (current to 2026-11-12); GAC-SPACE (modified 2022-09-14)]*

---

## 7.2 Who needs a licence

### 7.2.1 The licence requirement and its reach

Section 5 of the Act prohibits anyone from operating a remote sensing space system, directly or indirectly, except under a licence. Section 6 extends the prohibition to Canadian citizens, permanent residents, corporations incorporated or continued in Canada, and prescribed classes with a substantial connection to Canada, for their activities outside Canada [CA-RSSSA ss. 5, 6]. A Canadian university that operates a satellite from a foreign site is still caught; so is a Canadian company that owns a foreign-registered satellite.

GAC's guide answers the size question in its FAQ 5: there is no threshold of size or resolution, and any satellite that can sense the Earth's surface by means of electromagnetic waves must be licensed [GAC-RSSSA-GUIDE, Annex F, FAQ 5]. A 1U CubeSat with a phone camera is in scope if it can image the Earth. A foreign licence does not replace an RSSSA licence for activities in Canada, including storing and processing data, though GAC coordinates with foreign regulators and a copy of the foreign licence helps the review (FAQ 11).

### 7.2.2 Controlled activities and System Participants

The licence authorises the licensee to carry out controlled activities (commanding the satellite, receiving and processing raw data, distributing products) and lets the Minister designate, by licence condition, other persons as System Participants who may carry out specified controlled activities under the licence [CA-RSSSA ss. 2, 8(5)]. A contractor who performs a controlled activity needs a System Participant agreement; a telecommunications provider who only carries data does not, unless it performs a controlled activity (FAQ 7 and 13) [GAC-RSSSA-GUIDE]. Building an antenna station is not itself a controlled activity, though the station is covered by the law once it operates as part of the system (FAQ 20).

For a system with several ground stations, GAC analyses each station and lists it in the licence or in the System Participant agreements (FAQ 17). The Regulations prescribe what a System Participant agreement must contain (Schedule 1, item 32(c), sub-items (i) to (ix)) [CA-RSSSR, Schedule 1].

*[Source: CA-RSSSA ss. 5, 6, 8; GAC-RSSSA-GUIDE v2.1, Annex F, FAQs 5, 7, 11, 13, 17, 20]*

### 7.2.3 Applicability to EOSAT-1

EOSAT-1 carries a multispectral imager (443–865 nm, `mission.yaml`) that senses the Earth's surface; its operator is a Canadian university [EXTENSION E-2, proposed]; its mission control centre and archive are in Ottawa; and its five ground stations receive raw image data. It needs an RSSSA operating licence. The stations at Svalbard, Troll and O'Higgins, operated by non-Canadian providers, each perform controlled activities (receiving raw data and relaying commands), so each must be listed in the licence or bound by a System Participant agreement.

A spacecraft with no imager may still carry sensors that see the Earth. A star tracker images the limb when the Earth crosses its field of view, an infrared horizon sensor measures the Earth's radiation by design, and an inspection or deployment camera can catch the surface in the background. The Act and the Regulations set no threshold of size or resolution below which a sensor is ignored (§7.2.1), and the documents read for this book do not say whether such sensors make a spacecraft a remote sensing space system. The answer belongs to Global Affairs Canada, case by case. A team in that position puts the question in its pre-application contact with GAC, names each sensor, its field of view and what happens to its data, and keeps the written reply in the compliance register.

---

## 7.3 The application

### 7.3.1 Full and multi-stage routes

The guide offers two routes. A system able to produce high-grade remote sensing data completes the full application of Annex C, which follows Schedule 1 of the Regulations item by item. A system that meets an eligibility threshold may use the multi-stage application, beginning with a Stage 1 submission, with GAC able to ask for Stage 2 during its review. Annex D, which would set out the threshold, is referenced in the guide but was not published in the version read on 1 December 2026, so no threshold can be planned against; GAC encourages a preliminary consultation before any application [GAC-RSSSA-GUIDE §§ on application routes]. A university team should book that consultation as soon as it has a payload concept, because the answer decides how much documentation it must produce.

### 7.3.2 Schedule 1: the content list

Section 2 of the Regulations requires an application to contain the information and documents in Schedule 1, with a signed and dated declaration that it is true, complete and correct, and to cover the System Participants [CA-RSSSR s. 2]. Schedule 1 has 32 items; Table 7.1 groups them by the team member who prepares each.

**Table 7.1** — Schedule 1 of SOR/2007-66 grouped by the team member who prepares each item.

| Items | Content | Prepared by |
|---|---|---|
| 1–6 | Applicant identity and contact person; security screening forms for the contact person; entity details, directors, officers and owners; secured creditors and major indebtedness | University administration, legal and finance offices |
| 7–8 | Plans for communicating data and products; address where records are kept | Mission manager; data manager |
| 9–11 | System description; launch details; nominal orbit | Systems engineer; flight dynamics |
| 12 | Satellite disposal and space debris, sub-items (a) to (h): method of disposal, its reliability, duration, casualty probability, debris footprint, and (f) hazardous materials and dangerous goods at end of life | Systems engineer with Chapter 12 and L2 |
| 13 | Technical description of each satellite, sub-items (a) to (g): including (d) the attitude control subsystem (jerk, jitter, technology), (f) the sensor technology in sub-items (i) to (xvi), among them the spatial resolution of each sensor mode and how it was calculated, and (g) the minimum time between acquisition and delivery of data | Payload, AOCS and operations leads |
| 14–21 | Command protection plan | TT&C and ground-segment leads |
| 22–29 | Data protection plan | Ground-segment and data leads |
| 30 | A combined command and data protection plan, which may replace 14–29 | As above |
| 31 | Affiliated entities | Legal office |
| 32 | System Participants, with (c) the terms of each agreement in sub-items (i) to (ix) | Legal office with the mission manager |

*[Source: CA-RSSSR, Schedule 1 (current to 2026-11-12); GAC-RSSSA-GUIDE v2.1 (item 13(d) description)]*

The guide adds what it expects to see alongside the Schedule: preliminary and critical design review reports for each sensor type and satellite platform; copies of the ITU registration and the radiocommunication licence; for the ground segment, engineering and structural drawings, a municipal building permit, a network plan, an equipment list, the encryption methodology, environmental approval and, where applicable, a CRTC licence; and for the data, a general data description, an end-user licence agreement and a data disposal plan; plus copies of proposed and final System Participant agreements [GAC-RSSSA-GUIDE]. For a team that buys station time from commercial providers, much of the ground-segment documentation comes from the providers and must be requested early.

### 7.3.3 The three plans

**System disposal plan.** The Minister must approve a system disposal plan, and the guarantee arrangements that back it, before issuing a licence, and the licensee must then dispose of the satellites, the related cryptographic and information-assurance items, and the raw data and products as the plan requires, maintaining the guarantees until the plan has been carried out [CA-RSSSA s. 9]. The guide asks that the disposal plan meet the UN Space Debris Mitigation Guidelines [GAC-RSSSA-GUIDE]. The disposal plan is therefore wider than the debris plan of an ISED application: it covers the satellite's orbit (Schedule 1 item 12), the destruction of keys and command equipment, and the deletion of the raw-data archive.

**Command protection plan.** Items 14 to 21 describe how the licensee keeps exclusive control of the satellite: the command architecture, the authentication of telecommands, the security of the facilities that originate them, and the arrangements under which the Minister's orders for priority access and interruption of service would be executed (the guide's visible headings include orders on priority access and the transfer of control) [CA-RSSSR, Schedule 1; GAC-RSSSA-GUIDE].

**Data protection plan.** Items 22 to 29 follow the raw data from the satellite to the user: the general data protection strategy (22); the location and function of each facility, mobile ones included (23); a description and block diagram of each facility with coordinates and station masks (24); the communication architecture, including links, relay links and crosslinks (25); the content and format of raw data and products and any processing that alters image quality (26); a business-process diagram from order to delivery (27); the protection measures at each step, covering facility security screening, physical security, information assurance, transfers and communication to recipients (28); and the measures that enforce any licence restrictions on recipients, sensor modes, data types, timing, sensed territory and recipient locations (29) [GAC-RSSSA-GUIDE, Schedule 1 items 22–29]. Item 30 allows the two protection plans to be combined into one document covering items 14 to 29.

### 7.3.4 People: reliability status

The contact person named in the application must hold at least Reliability Status under the Government of Canada's security screening, with a higher level for highly sensitive systems. The guide lists the forms (TBS/SCT 330-23, 330-47 and 330-60, and the RCMP fingerprint form C216-C), notes that GAC does not administer them, and accepts clearances granted under the Controlled Goods Program instead [GAC-RSSSA-GUIDE]. The clearance takes time and should be started when the application is planned.

---

## 7.4 Licence conditions and ministerial powers

### 7.4.1 Conditions in every licence

Section 8 of the Act sets the mandatory conditions. The licensee must keep control of the system and of its raw data and remote sensing products, and must not let anyone else carry out controlled activities except under the licence. A condition generally requires raw data about the territory of a foreign country to be made available to that country's government. The Minister may add conditions on cryptography, on System Participants and on restrictions on sharing raw data or products. A licence is not transferable without the Minister's consent and runs for the term the Minister specifies [CA-RSSSA s. 8].

The Regulations add the conditions attached to every licence, among them section 12(d), which requires the licensee to evaluate the system disposal plan regularly and to apply without delay for any amendment it needs [CA-RSSSR s. 12(d)]. That condition is the RSSSA's equivalent of the ISED requirement to update the debris plan when the orbit or the design changes (Chapter 5).

### 7.4.2 Interruption of service and priority access

Two powers distinguish the RSSSA from a radio licence. Under section 14, the Minister of Foreign Affairs may order a licensee to interrupt or restrict its operations where they would harm Canada's international relations or breach its international obligations, and the Minister of National Defence may make a similar order where defence or the Canadian Forces are at risk; an order can take effect immediately, and the licensee has 15 days to make representations. Under section 15, ministers may order a licensee to provide services to the Crown, in the interests of international relations and obligations (Foreign Affairs), defence (National Defence) or policing, intelligence, critical infrastructure and emergency preparedness (Public Safety), each order stating its duration [CA-RSSSA ss. 14, 15]. The Regulations cap the payment a minister makes for priority-access services (s. 14 of the Regulations) [CA-RSSSR].

For an operations team these powers become procedures. An interruption order is a command constraint that may arrive at any time and take effect at once: the team must be able to stop imaging (or downlinking, or distribution) of a specified area or to specified recipients within the time the order allows, and to show afterwards that it did. A priority-access order is a tasking request that displaces the mission's own plan. Both need a card, a named owner on each shift, and a log; Problem 7.5 asks for the card.

*[Source: CA-RSSSA ss. 8, 9, 14, 15; CA-RSSSR ss. 12(d), 14]*

---

## 7.5 Reporting, records and penalties

The Regulations turn the licence into a calendar of reports [CA-RSSSR].

- **Decision periods (s. 7).** The Minister decides a licence application within 180 days after the required information is provided, and an amendment or renewal within 90 days; if a decision cannot be made in time, the Minister notifies the applicant of the outstanding issues.
- **Design reviews (s. 20).** Preliminary and critical design review reports go to the Minister within 45 days after each review.
- **Launch (ss. 21, 22).** Reports, as soon as feasible, on the launch contract and on delivery of the flight sensors; a launch report at least 45 days before a planned launch, with changes reported without delay.
- **Operations (s. 23).** A report within 21 days after a satellite becomes operational, fails to become operational, or becomes inoperable.
- **Incidents (s. 15).** Notice to the Minister as soon as feasible when the licensee has reasonable grounds to believe that the system endangers the environment, public health, persons or property; that control of a satellite is lost or at risk; that cryptography or information assurance is malfunctioning; that raw data have been communicated without authority; that a product was provided in breach of a condition; or that the security of the system has been breached. A written report follows within 21 days of the notice.
- **Records (s. 16).** Records of sales orders, commands, raw data, archiving and disposal, catalogues, uses, communications and priority-service payments are kept for one year.
- **Archive (s. 17).** Raw data are archived for at least 15 months. Before disposing of raw data, the licensee notifies the Minister; the notice cannot be sent until 12 months of the period have passed, and disposal cannot take place until three months after the notice. Sections 18 and 19 let the Minister inform authorised recipients of the proposed disposal and request the data.

The Act's offences carry fines of up to $50 000 or 18 months' imprisonment for an individual and up to $250 000 for others for operating without a licence or breaching an interruption order, and up to $25 000 or six months and $125 000 for some lesser contraventions, including breach of a priority-access order [CA-RSSSA s. 38]. Designated violations attract administrative monetary penalties of up to $5 000 for individuals and $25 000 for others [CA-RSSSA s. 23]; Schedule 2 of the Regulations sets the ranges for each provision [CA-RSSSR, Schedule 2].

![Figure 7.1](figures/out/fig_L1_07_1_rsssa_flow.png)

**Figure 7.1** — RSSSA licensing flow and the review periods and reports of SOR/2007-66, with EOSAT-1's launch-report date.

*[Source: CA-RSSSA ss. 8, 9, 14, 15; CA-RSSSR ss. 7, 15–17, 20–23; GAC-SPACE; date from `analysis/ch07_rsssa.py` C7.3. Drawn for this book.]*

---

## 7.6 Ground stations abroad and System Participants

A high-latitude ground network is the normal case for a polar-orbiting satellite, and most such networks cross borders. The RSSSA handles foreign stations through the licence listing and System Participant agreements: each station is analysed and listed (FAQ 17), each foreign entity performing a controlled activity is bound by an agreement whose terms the Regulations prescribe, and the data protection plan describes the protection of every link and facility, including encryption [GAC-RSSSA-GUIDE; CA-RSSSR, Schedule 1 items 23–25, 32]. A foreign entity does not need a Canadian subsidiary to take part, though GAC treats each case individually (FAQ 21).

Two engineering consequences follow for a team that uses commercial stations. First, the encryption of the space-to-ground link becomes a licensing matter: if raw image data arrive in clear at a foreign station, that station is receiving raw data, and the protection plan must say how the data are protected there. Encrypting the payload downlink end to end, so that the station relays ciphertext to the licensee's facility, reduces what each foreign station must undertake. Second, the station provider's own national rules apply to it: the station operates under its own country's licences, and that country may have its own remote-sensing or station regulations. The RSSSA does not displace them, and a station in Antarctica raises questions under the Antarctic Treaty system that the station operator normally answers. This book has not verified the Norwegian rules for the Svalbard and Troll stations, which are listed as a candidate source to check (SOURCES.md §G, NO-SPACE).

![Figure 7.2](figures/out/fig_L1_07_2_ground_segment.png)

**Figure 7.2** — EOSAT-1 ground segment and data flows across jurisdictions. Contact minutes per day are for the 48 hours from T-0 (Section 7.8.3).

*[Source: `orbit.yaml` ground_stations; `analysis/ch07_rsssa.py` C7.5; E-2, E-3. Drawn for this book.]*

---

## 7.7 The US comparison: NOAA's tiers

In the United States, private remote sensing systems are licensed by the Department of Commerce through NOAA under 15 CFR Part 960, rewritten by a final rule of 20 May 2020 that took effect on 20 July 2020 [US-NOAA-2020]. The rule sorts systems into three tiers by whether the unenhanced data they produce are already available: broadly, Tier 1 for systems whose data are substantially the same as data available from other sources, Tier 2 for data available only from other US-licensed systems, and Tier 3 for systems with novel capabilities. The lower tiers carry fewer conditions. NOAA must decide an application within 60 days, and the rule sets out scope exclusions for systems that fall outside the licensing requirement.

The difference in philosophy is plain. The RSSSA licenses every system that can sense the Earth and then tailors the conditions; the NOAA rule ties the burden to the capability's novelty in the market. EOSAT-1, whose 33 m four-band visible and near-infrared imagery sits between Landsat's 30 m and Sentinel-2's 10–60 m (`payload.yaml` comment), would be a low-tier system under NOAA's logic if it were US-licensed, and a full RSSSA licensee in Canada. Chapter 9 compares the two regimes on lead time and cost; Problem 7.6 asks you to place EOSAT-1 in the tiers.

*[Source: US-NOAA-2020, 85 FR 30790, 20 May 2020]*

---

## 7.8 EOSAT-1 worked examples

### 7.8.1 Worked example 1: the resolution and coverage statement (Schedule 1 item 13(f))

**Inputs.** Altitude $h$ = 513 km (`orbit.yaml` `altitude_km`); pixel pitch $p$ = 5.5 µm, focal length $f$ = 84.5 mm, 8 192 pixels across track (`payload.yaml`); bands 443, 560, 665 and 865 nm (`mission.yaml`); clear aperture $D$ = 30 mm [EXTENSION E-1, proposed in `EOSAT1_EXTENSIONS.md`, f/2.8]; Earth equatorial radius $R_E$ = 6 378.137 km.

**Method.** The nadir ground sample distance (GSD) follows from similar triangles,

$$\mathrm{GSD} = \frac{h\,p}{f}$$

and, as a second route, from the instantaneous field of view $\mathrm{IFOV} = p/f$ times the range. The half field of view is $\eta = \arctan(N p / 2f)$ for $N$ pixels. The flat-Earth swath is $2h\tan\eta$. On a spherical Earth, the elevation $\varepsilon$ at the swath edge follows from

$$\cos\varepsilon = \frac{\sin\eta}{\sin\rho}$$

with $\rho = \arcsin\left(R_E/(R_E+h)\right)$ the angular radius of the Earth seen from the satellite; the Earth-central angle is $\lambda = 90° - \eta - \varepsilon$ and the swath is $2R_E\lambda$. The optical resolution limit is the Rayleigh criterion at the longest band, projected to the ground:

$$\delta_{\mathrm{diff}} = 1.22\,\frac{\lambda_{\max}}{D}\,h$$

The application states the larger of the GSD and the diffraction limit as the spatial resolution, with the method. At the swath edge the slant range is longer and the line of sight oblique, so the across-track footprint grows to $\mathrm{GSD}_{\mathrm{edge}} = d_{\mathrm{edge}}\,p/(f\sin\varepsilon)$.

**Result.** Table 7.2, with the 450 km and 600 km values for comparison (Problem 7.2).

**Table 7.2** — EOSAT-1 imager geometry for the RSSSA statement.

| Quantity | 450 km | 513 km (EOSAT-1) | 600 km |
|---|---|---|---|
| Nadir GSD (m) | 29.29 | 33.39 | 39.05 |
| Swath, flat Earth (km) | 239.9 | 273.5 | 319.9 |
| Swath, spherical Earth (km) | 240.6 | 274.3 | 321.0 |
| Elevation at swath edge (°) | 74.0 | 73.8 | 73.6 |
| Across-track GSD at swath edge (m) | 31.6 | 36.1 | 42.3 |
| Rayleigh limit at 865 nm, D = 30 mm (m) | 15.8 | 18.0 | 21.1 |

*[Source: `analysis/ch07_rsssa.py`, section C7.1; NUMBERS.md H1]*

![Figure 7.3](figures/out/fig_L1_07_3_swath_gsd.png)

**Figure 7.3** — EOSAT-1 imager geometry against altitude: nadir and swath-edge GSD with the Rayleigh limit for the proposed 30 mm aperture (left), and the flat and spherical swaths against the courseware's 240 km (right).

*[Source: `analysis/ch07_rsssa.json`; figure script `figures/scripts/fig_L1_07_3_swath_gsd.py`]*

The statement for the application at the operational altitude reads: "Spatial resolution 33.39 m at nadir (ground sample distance, computed as altitude × pixel pitch / focal length at 513 km), 36.1 m across track at the swath edge; optical diffraction limit 18.0 m at 865 nm for a 30 mm aperture, finer than the pixel, so the system is pixel-limited; swath 274.3 km on a spherical Earth (full field of view 29.856°); four spectral bands centred at 443, 560, 665 and 865 nm." An application would add the modulation transfer function at Nyquist from P1 once it exists, because a regulator reading "33 m" will want to know how much contrast survives at that scale.

**Check.** The IFOV route gives 65.09 µrad × 513 km = 33.39 m, the same value, and the `payload.yaml` comment gives 33.4 m. The flat and spherical swaths agree to 0.3 %, as they must when the edge elevation is near 74°, and the spherical value is the larger, as it must be. The Airy blur diameter, $2.44\lambda N$ = 5.94 µm at 865 nm and f/2.82, is close to the 5.5 µm pixel, which is the pixel-matched design E-1 assumed. GSD scales linearly with altitude: 33.39 × 450/513 = 29.29 m, as in the table.

### 7.8.2 Design-review finding L1-DR-08: which swath to declare

**Finding.** The courseware and the owner ruling of August 2026 describe a 240 km swath; at the 513 km operational altitude the configured optics give 273.5 km (flat) and 274.3 km (spherical), 14.0 % wider. The `payload.yaml` comment records the inconsistency and leaves the re-derivation of the field of view as an owner decision. An RSSSA application must state what the system does, so it cannot quote 240 km while the satellite flies at 513 km with the configured optics.

**Options.** (1) Declare 274.3 km and the 33.39 m GSD, as computed. (2) Re-derive the field of view to restore 240 km at 513 km, which narrows the swath and leaves the GSD at 33.39 m (the GSD depends on pitch and focal length only). (3) Declare 240 km as the processed product swath and the full 274.3 km as the sensor capability; GAC assesses capability, so the sensor figure would still have to appear.

**Recommendation for the author.** Option 1, unless the author takes the field-of-view decision for other reasons; in either case the application uses the computed values, and the courseware's 240 km is labelled as the value at the retired 450 km altitude (Table 7.2 shows 239.9 km there).

### 7.8.3 Worked example 2: imaging opportunity by jurisdiction

**Inputs.** The `orbit.yaml` TLE propagated with SGP4 from T-0 at 10 s steps for seven days, and for a second week starting 2026-12-21; the 274.3 km spherical swath (half-width 137.15 km); daylight taken as a solar zenith angle at the sub-satellite point below 80°; coarse outlines of Canada and the United States hand-coded to about one degree, with the Arctic archipelago enclosed with its channels (assumed: the outlines are adequate for an order-of-magnitude estimate and not for boundary work; their areas are 10.83 and 9.72 million km², larger than the true land areas because water inside the outlines is counted).

**Method.** At each step, test the sub-satellite point and the two swath-edge points against each outline (ray casting on longitude and latitude), and count daylit time. Check the nadir time over each outline against an analytic estimate that ignores Earth rotation and treats longitude as uniformly sampled: for a circular orbit of inclination $i$, the fraction of time spent between latitudes $\phi_1$ and $\phi_2$ is

$$F = \frac{1}{\pi}\left[\arcsin\frac{\sin\phi_2}{\sin i} - \arcsin\frac{\sin\phi_1}{\sin i}\right]$$

summed over the outline in latitude rows, each weighted by the fraction of longitude it covers.

**Result.**

**Table 7.3** — Daily imaging opportunity over Canada and the USA (minutes per day; coarse outlines).

| Quantity | Canada, August | Canada, December | USA, August | USA, December |
|---|---|---|---|---|
| Nadir over territory, day and night | 47.2 | 46.7 | 25.7 | 26.3 |
| Nadir over territory, daylit | 23.1 | 1.6 | 12.8 | 9.7 |
| Any part of the swath over territory, daylit | 27.6 | 2.2 | 15.5 | 10.9 |
| Analytic nadir estimate (check) | 47.0 | | 26.1 | |

*[Source: `analysis/ch07_rsssa.py`, section C7.4]*

The satellite is daylit for 627 minutes a day in the August week (43.5 % of each orbit). Of that, about 28 minutes see Canada and about 16 minutes see the United States. In December, the Canadian figure falls to 2.2 minutes, because most of Canada is in darkness or under a low sun at the satellite's local time.

**Check.** The SGP4 nadir times agree with the analytic dwell estimate to 0.4 % for Canada (47.2 against 47.0 minutes) and 1.5 % for the USA (25.7 against 26.1). The analytic estimate knows nothing about the orbit's node or the Earth's rotation, so the agreement confirms that the propagation and the polygon tests are consistent; it does not validate the outlines themselves.

**Reading.** EOSAT-1 spends more of its daylit time able to image other countries' territory than Canada's. Over the August week, the US share alone is more than half the Canadian figure, and the rest of the world (including oceans) takes most of the 627 minutes. The Act's foreign-territory condition (Section 7.4.1) and the Minister's interruption power (Section 7.4.2) are therefore operational matters for a Canadian licensee, whose system's normal use is to image places outside Canada.

![Figure 7.4](figures/out/fig_L1_07_4_footprint.png)

**Figure 7.4** — One day of EOSAT-1 ground track from T-0 with daylit segments (solar zenith below 80°) and the coarse Canada and USA outlines used in the analysis.

*[Source: `analysis/ch07_rsssa.py` and `ch07_footprint_samples.npz`; figure script `figures/scripts/fig_L1_07_4_footprint.py`]*

The same propagation gives the contact time at each station over the 48 hours from T-0 (Table 7.4), which tells the data protection plan where the raw data go.

**Table 7.4** — Contacts per station and jurisdiction, 48 hours from T-0, 5° mask.

| Station | Jurisdiction | Passes per day | Contact (min/day) | O1 Table 10.1 passes per day |
|---|---|---|---|---|
| Svalbard | Norway (Svalbard) | 13.0 | 99.8 | 13.0 |
| Troll | Antarctica (Norwegian station) | 11.0 | 85.2 | 11.0 |
| Inuvik | Canada | 10.5 | 76.8 | 10.5 |
| Iqaluit | Canada | 9.0 | 59.0 | 9.0 |
| O'Higgins | Antarctica (German station at a Chilean base) | 8.0 | 58.9 | 8.0 |

*[Source: `analysis/ch07_rsssa.py`, section C7.5]*

**Check.** The pass counts match O1 Table 10.1, which was computed with the simulator's own propagator, at every station. The two Canadian stations carry 135.8 minutes a day, 35.8 % of EOSAT-1's contact time; the other 64.2 % is at foreign stations, which is the quantitative case for System Participant agreements and an encrypted downlink.

### 7.8.4 Worked example 3: the data protection plan skeleton

**Inputs.** The five stations (Table 7.4); the payload store of 20 000 MB and the 4 MB image (`payload.yaml`); open Level-1 products under CC BY 4.0 within 24 hours, raw data retained by the operator [EXTENSION E-3]; the S-band downlink and the 4 kbit/s telecommand uplink (`ttc.yaml`).

**Method.** Follow Schedule 1 items 22 to 29 and fill each with the EOSAT-1 facts, marking what must be designed.

**Result.** Table 7.5.

**Table 7.5** — Skeleton of EOSAT-1's data protection plan (Schedule 1 items 22–29).

| Item | EOSAT-1 content | Status |
|---|---|---|
| 22 Strategy | Raw data encrypted on board and decrypted only in the Ottawa facility; foreign stations relay ciphertext; open products released only after processing | Design decision needed: on-board encryption is not in the configuration |
| 23 Facilities | Satellite store (20 000 MB, about 5 000 images of 4 MB); stations at Iqaluit, Inuvik, Svalbard, Troll, O'Higgins; Ottawa control centre and archive | From configuration |
| 24 Facility description | Station coordinates and 5° masks from `orbit.yaml`; antenna sizes and G/T from `planning/ground_stations.yaml` | From configuration |
| 25 Communication architecture | S-band downlink at 2 200 MHz (1–128 kbit/s); telecommand uplink at 2 025 MHz, 4 kbit/s; terrestrial links from each station to Ottawa | Terrestrial links to be specified |
| 26 Data content and format | Raw frames of four bands at 12 bit; on-board compression (ratio 1.5–4.0); Level-1 products | See finding L1-DR-09 |
| 27 Business process | Tasking from the Ottawa planner; acquisition; downlink; archive; Level-1 processing; open release within 24 h | Draft from O1 Chapter 8 |
| 28 Protection measures | Facility screening and physical security at Ottawa; provider measures at each station under System Participant agreements; encryption of terrestrial links | Agreements to be negotiated |
| 29 Licence restrictions | Means to withhold acquisition or release of a specified area or period on an interruption order | Card to be written (Problem 7.5) |

*[Source: CA-RSSSR, Schedule 1 items 22–29; GAC-RSSSA-GUIDE; EOSAT-1 configuration as cited; `analysis/ch07_rsssa.py` C7.2]*

### 7.8.5 Design-review finding L1-DR-09: the image size in the data plan

**Finding.** The configured image size of 4 MB is a courseware abstraction, about 25 times smaller than the physical raw frame implied by the focal-plane geometry (8 192 pixels × 4 bands × 12 bit × 2 048 lines = 100.7 MB, 25.2 times larger); `payload.yaml` records the gap and the reason for keeping it. Item 26 of the data protection plan (content and format of raw data) and the archive obligation of section 17 (raw data kept at least 15 months) must be sized on the physical frame.

**Options.** (1) State the physical frame size in the application and size the archive on it, leaving the simulator's 4 MB for training; (2) reduce the physical frame (fewer lines per capture) so that the two agree; (3) state the compressed size (1.0–2.7 MB per 4 MB in the configuration's terms, scaled by 25.2 to the physical frame).

**Recommendation for the author.** Option 1. The simulator need not change; the licensing documents must say what the satellite produces.

---

## 7.9 How you know you are compliant

- **Applicability** is verified by GAC's response to a preliminary consultation, kept as a record.
- **The resolution statement** is verified by analysis (Table 7.2) with an independent route, and later by in-orbit measurement of the modulation transfer function and geolocation during commissioning, reported to GAC if the measured values differ from those declared.
- **The three plans** are verified by review: the disposal plan against Chapter 12 and the UN guidelines; the command and data protection plans against Schedule 1 items 14–29, item by item, at the mission's preliminary and critical design reviews, whose reports then go to GAC within 45 days (s. 20).
- **Operational conditions** are verified by procedures and logs: an interruption-of-service card exercised in a rehearsal; incident notices and 21-day reports tracked as records; the raw-data archive's retention and disposal notices tracked against the 15-month, 12-month and 3-month rules of section 17.
- **Foreign stations** are verified by the signed System Participant agreements and their listing in the licence.

---

## Summary

The RSSSA requires a licence to operate any system that can sense the Earth's surface, with no size or resolution threshold, and reaches Canadian citizens, permanent residents and corporations abroad. The licensed system includes the control centre and the data facilities, which remain covered after the satellites stop. An application follows the 32 items of Schedule 1 to SOR/2007-66: identity and security screening, system and orbit, the disposal plan (item 12), the satellite and sensor description including the spatial resolution and how it was calculated (item 13), and the command and data protection plans (items 14–30), with System Participant agreements for others who perform controlled activities. The Minister decides within 180 days of a complete application (90 for amendments), must approve the disposal plan and its guarantee before issuing a licence, and may order interruption of service or priority access. The licensee reports design reviews within 45 days, the launch at least 45 days ahead, operational status within 21 days, incidents as soon as feasible with a written report in 21 days, and archives raw data for at least 15 months.

For EOSAT-1 the application states a nadir GSD of 33.39 m, 36.1 m across track at the swath edge, a diffraction limit of 18.0 m for the proposed 30 mm aperture, and a 274.3 km swath at 513 km (finding L1-DR-08 on the courseware's 240 km). The satellite can image Canada for about 28 daylit minutes a day in August and about 2 in December, and the United States for about 16; 64.2 % of its contact time is at foreign stations. The data protection plan must be sized on the 100.7 MB physical frame (finding L1-DR-09), and an encrypted payload downlink would simplify the agreements with foreign stations. In the US, NOAA's three tiers tie the regulatory burden to the novelty of the data.

---

## Problems

**7.1** Decide whether each system needs an RSSSA licence and give the provision or FAQ that decides it: (a) a Canadian university 1U satellite with a 2-megapixel camera for public outreach; (b) a Canadian company that buys a foreign-built imaging satellite, registers it abroad and operates it from Norway; (c) a foreign operator that downlinks raw data to a station it rents in Canada; (d) a Canadian satellite carrying only a star camera for attitude determination, which never points at the Earth.

**7.2** Compute the nadir GSD, the flat and spherical swaths and the across-track GSD at the swath edge for EOSAT-1 at 450 km and 600 km, and write the resolution statement for each altitude as Schedule 1 item 13(f) requires. At which altitude would the Rayleigh limit at 865 nm be closest to the GSD, and what is the ratio there?

**7.3** Draft the headings of EOSAT-1's command protection plan (Schedule 1 items 14–21), and under each name the EOSAT-1 facility, procedure or design feature it covers. Identify one feature the configuration does not yet have.

**7.4** List the System Participant agreements EOSAT-1 needs for its five ground stations and its archive, and state for each which controlled activity the participant performs. Which station's agreement would raise questions outside the RSSSA, and why?

**7.5** Write the operations card for an interruption-of-service order under section 14 of the Act: trigger, authority, steps to stop acquisition over a specified area within one orbit, the verification, and the record. How long does the licensee have to make representations?

**7.6** Place EOSAT-1 in NOAA's tier system as if it were licensed in the US, and explain the reasoning. What would move it to a higher tier?

**7.7** Using Table 7.3, compute the fraction of EOSAT-1's daylit time in the August week during which some part of the swath lies over Canada, and over the USA. By what factor does the Canadian figure fall from August to December?

**7.8** For T-0 = 2026-08-20, give the latest date for a complete RSSSA application if the licence must be in place 60 days before launch, the latest launch report date, and the date by which the operational report is due if commissioning ends 60 days after launch.

### Answers

**7.1** (a) Licence needed: no size or resolution threshold (FAQ 5). (b) Licence needed: s. 6 reaches Canadian corporations abroad; a foreign licence does not replace it (FAQ 11). (c) The foreign operator's activity in Canada (receiving and storing raw data) is a controlled activity in Canada; GAC would require it to be licensed or covered (FAQ 11, 20); confirm with GAC. (d) Does not sense the Earth's surface, so outside the definition on its design; confirm with GAC in writing.

**7.2** 450 km: GSD 29.29 m, swath 239.9 km (flat) / 240.6 km (spherical), edge GSD 31.6 m. 600 km: GSD 39.05 m, swath 319.9 / 321.0 km, edge GSD 42.3 m. Rayleigh limit 15.8 m and 21.1 m; the ratio limit/GSD is the same at every altitude (0.54), because both scale with altitude, so no altitude brings them closer.

**7.3** Headings: command architecture; telecommand authentication and encryption; facilities that originate commands (Ottawa); station relay arrangements; key management; operator screening; arrangements for priority access and interruption orders; transfer of control. Missing in the configuration: telecommand authentication or encryption is not modelled.

**7.4** Svalbard, Troll and O'Higgins station providers (receiving raw data, relaying commands); Iqaluit and Inuvik operators if not the licensee (same activities); any external archive or processing provider. The O'Higgins and Troll stations are in Antarctica, where the Antarctic Treaty system and the station operators' national rules apply.

**7.5** Card elements: trigger (written order from the Minister of Foreign Affairs or National Defence); authority (Flight Director with Mission Manager); steps (inhibit acquisition over the area in the planner, uplink the revised plan at the next pass, purge or quarantine affected raw data in the archive, suspend distribution); verification (no acquisition in the area on the next orbit's plan and telemetry); record (order, times, actions, report to GAC). Representations within 15 days.

**7.6** A low tier (Tier 1 in outline): unenhanced 33 m four-band VNIR imagery is substantially the same as data available from government sources such as Landsat (30 m). Novel capability (for example finer resolution unavailable elsewhere, or a new sensing modality) would move it higher.

**7.7** Canada 27.6/626.9 = 4.4 %; USA 15.5/626.9 = 2.5 %. Factor 27.6/2.2 = 12.5.

**7.8** Application by 2025-12-23; launch report by 2026-07-06; operational report by 2026-11-09.

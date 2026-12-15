# S7 — Flight Software: Processor and FPGA — Sources

Every reference the plan relies on. Format per entry: **key**, full citation, URL, open/closed, date
checked, what it supports in this volume. "Checked" means the page or document was opened on that date
and the title, identifier, date and (where given) authors matched what is written here.

How each entry was checked is stated in the last column of the status line:

- **F** — fetched directly on 2026-12-01 and the bibliographic data read from the page or PDF.
- **L** — confirmed on 2026-12-01 from the ECSS "Active standards" or "Active handbooks" list page
  (https://ecss.nl/standards/active-standards/, https://ecss.nl/hbs/active-handbooks/), which gives the exact title, identifier and date.
- **S** — confirmed in the 2026-12-03 review by web search (title, identifier and URL in the search results) where a direct fetch was blocked.
- **G** — taken on 2026-12-15 from the research notes of the author's GenCube project (note 04, prior art and frameworks; note 05, CAN and CSP units; note 09, unit protocols), which opened the page or cloned the repository on the date given in the entry. Not re-opened for this volume, except where the entry says the clone was inspected again.
- **R** — URL and citation already verified for an earlier volume of this series (O1, D1 or O2
  reference lists in this repository); not re-fetched in this pass because the web-search budget for
  the session ran out. Re-fetch before drafting the chapter that uses it.

Licence note: ECSS documents are free after registration at ecss.nl and are cited as open (brief §3).
CCSDS Blue, Magenta and Green Books are free downloads. NASA directives, standards and technical reports
are US government works.

---

## A. ECSS standards and handbooks

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| ECSS-E-40 | ECSS, *Space engineering — Software* (ECSS-E-ST-40C Rev.1), ECSS Secretariat, ESA-ESTEC, 30 April 2025. Cancels and replaces ECSS-E-ST-40C (6 March 2009). | https://ecss.nl/standard/ecss-e-st-40c-rev-1-software-30-april-2025/ | Open (registration) | 2026-12-01 F | Ch. 2 software life cycle, reviews, DRDs; Ch. 15 verification and validation processes; Ch. 11 maintenance |
| ECSS-Q-80 | ECSS, *Space product assurance — Software product assurance* (ECSS-Q-ST-80C Rev.2), 30 April 2025. | https://ecss.nl/standard/ecss-q-st-80c-rev-2-software-product-assurance-30-april-2025/ | Open | 2026-12-01 F | Ch. 2 criticality categories, PA plan; Ch. 14 coding standards, metrics; Ch. 15 coverage and independent V&V |
| ECSS-E-HB-40 | ECSS, *Software engineering handbook* (ECSS-E-HB-40A), 11 December 2013. | https://ecss.nl/hbstms/ecss-e-hb-40a-software-engineering-handbook-11-december-2013/ | Open | 2026-12-01 L | Ch. 2 guidance on applying E-40; Ch. 4 architecture practice |
| ECSS-E-HB-40-01 | ECSS, *Agile software development handbook* (ECSS-E-HB-40-01A), 7 April 2020. | https://ecss.nl/home/ecss-e-hb-40-01a-agile-software-development-handbook-7-april-2020/ | Open | 2026-12-01 L | Ch. 2 agile tailoring for small teams and CubeSats |
| ECSS-Q-HB-80-01 | ECSS, *Reuse of existing software* (ECSS-Q-HB-80-01A), 5 December 2011. | https://ecss.nl/hbstms/ecss-q-hb-80-01a-reuse-of-existing-software/ | Open | 2026-12-01 L | Ch. 4 reuse of RTEMS, FreeRTOS, cFS and F Prime; Ch. 2 qualification of reused software |
| ECSS-Q-HB-80-03 | ECSS, *Software dependability and safety* (ECSS-Q-HB-80-03A Rev.1), 20 November 2017. | https://ecss.nl/hbstms/20347/ | Open | 2026-12-01 L | Ch. 9 software FMECA; Ch. 14 fault-tolerant design; Ch. 2 criticality analysis |
| ECSS-Q-HB-80-04 | ECSS, *Software metrication handbook* (ECSS-Q-HB-80-04A), 30 March 2011. | https://ecss.nl/hbstms/ecss-q-hb-80-04a-software-metrication-handbook/ | Open | 2026-12-01 L | Ch. 15 quality metrics (complexity, coverage, defect density) |
| ECSS-PUS | ECSS, *Space engineering — Telemetry and telecommand packet utilization* (ECSS-E-ST-70-41C), 15 April 2016. | https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/ | Open | 2026-12-03 F (review: ecss.nl page; title, ECSS-E-ST-70-41C and 15 April 2016 confirmed) | Ch. 6–10 every PUS-C service, packet data field structure, tailoring rules |
| ECSS-OBCP | ECSS, *Space engineering — Spacecraft on-board control procedures* (ECSS-E-ST-70-01C), 16 April 2010. | https://ecss.nl/standard/ecss-e-st-70-01c-on-board-control-procedures/ | Open | 2026-12-01 L | Ch. 8 OBCP engine, languages, validation of on-board procedures |
| ECSS-E-70-11 | ECSS, *Space engineering — Space segment operability* (ECSS-E-ST-70-11C Rev.1), 15 October 2025. | https://ecss.nl/standard/ecss-e-st-70-11c-rev-1-space-segment-operability-15-october-2025/ | Open | 2026-12-03 F (review: ecss.nl page; ECSS-E-ST-70-11C Rev.1, 15 October 2025 confirmed) | Ch. 6 telecommand verification; Ch. 7 monotonic on-board time; Ch. 8–9 autonomy levels and on-board fault management; Ch. 11 critical loads |
| ECSS-E-70-31 | ECSS, *Ground systems and operations — Monitoring and control data definition* (ECSS-E-ST-70-31C), 31 July 2008. | https://ecss.nl/standard/ecss-e-st-70-31c-ground-systems-and-operations-monitoring-and-control-data-definition/ | Open | 2026-12-03 F (review: ecss.nl page; ECSS-E-ST-70-31C, 31 July 2008 confirmed) | Ch. 6 the TM/TC database as a software artefact |
| ECSS-SMP | ECSS, *Simulation modelling platform — Level 1* (ECSS-E-ST-40-07C Rev.1), 5 August 2025. | https://ecss.nl/standard/ecss-e-st-40-07c-rev-1-simulation-modelling-platform-level-1-5-august-2025/ | Open | 2026-12-01 L | Ch. 15 software validation facilities and simulator models (the simulator's `smdl/` output) |
| ECSS-SMP2 | ECSS, *Simulation modelling platform — Level 2* (ECSS-E-ST-40-08C), 5 August 2025. | https://ecss.nl/standard/ecss-e-st-40-08c-simulation-modelling-platform-level-2-5-august-2025/ | Open | 2026-12-01 L | Ch. 15 (further reading on simulator interoperability) |
| ECSS-E-20-40 | ECSS, *ASIC, FPGA and IP Core engineering* (ECSS-E-ST-20-40C), 11 October 2023. | https://ecss.nl/standard/ecss-e-st-20-40c-asic-fpga-and-ip-core-engineering-11-october-2023/ | Open | 2026-12-01 L | Ch. 12 FPGA development flow, reviews, design documentation; Ch. 13 verification plan |
| ECSS-Q-60-03 | ECSS, *ASIC, FPGA and IP Core product assurance* (ECSS-Q-ST-60-03C), 11 October 2023. | https://ecss.nl/standard/ecss-q-st-60-03c-asic-fpga-and-ip-core-product-assurance-11-october-2023/ | Open | 2026-12-01 L | Ch. 12–13 PA of FPGA designs, IP core qualification, verification coverage |
| ECSS-E-HB-20-40 | ECSS, *Engineering techniques for radiation effects mitigation in ASICs and FPGAs handbook* (ECSS-E-HB-20-40A), 11 October 2023. | https://ecss.nl/home/ecss-e-hb-20-40a-engineering-techniques-for-radiation-effects-mitigation-in-asics-and-fpgas-handbook/ | Open | 2026-12-01 L | Ch. 13 TMR, EDAC, scrubbing, safe FSM encoding; Ch. 10 memory EDAC |
| ECSS-Q-60-15 | ECSS, *Radiation hardness assurance* (ECSS-Q-ST-60-15C Rev.1), 20 March 2025. | https://ecss.nl/standard/ecss-q-st-60-15c-rev-1-radiation-hardness-assurance-20-march-2025/ | Open | 2026-12-01 L | Ch. 10 and 13 SEE rate as an input to software and FPGA mitigation (interface with D3, S6) |
| ECSS-E-10-12 | ECSS, *Methods for the calculation of radiation received and its effects, and a policy for design margins* (ECSS-E-ST-10-12C), 15 November 2008, Corr.1 22 February 2017. | https://ecss.nl/standard/ecss-e-st-10-12c-methods-for-the-calculation-of-radiation-received-and-its-effects-and-a-policy-for-design-margins/ | Open | 2026-12-01 L | Ch. 10 SEU-rate method behind extension E-6 |
| ECSS-SpW | ECSS, *SpaceWire — Links, nodes, routers and networks* (ECSS-E-ST-50-12C Rev.1), 15 May 2019. | https://ecss.nl/standard/ecss-e-st-50-12c-rev-1-spacewire-links-nodes-routers-and-networks-15-may-2019/ | Open | 2026-12-01 L | Ch. 4 and 12 on-board buses (comparison with EOSAT-1's CAN) |
| ECSS-CAN | ECSS, *CANbus extension protocol* (ECSS-E-ST-50-15C), 1 May 2015. | https://ecss.nl/standard/ecss-e-st-50-15c-space-engineering-canbus-extension-protocol-1-may-2015/ | Open | 2026-12-01 L | Ch. 4 EOSAT-1 dual CAN bus, bus redundancy management in software |
| ECSS-E-80 | ECSS, *Space engineering — Security in space systems lifecycles* (ECSS-E-ST-80C), 1 July 2024. | https://ecss.nl/standard/ecss-e-st-80c-space-engineering-security-in-space-systems-lifecycles/ | Open | 2026-12-01 F | Ch. 16 security requirements through the life cycle |
| ECSS-E-10-02 | ECSS, *Space engineering — Verification* (ECSS-E-ST-10-02C Rev.1), 1 February 2018. | https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/ | Open | 2026-12-03 F (review: ecss.nl page; ECSS-E-ST-10-02C Rev.1, 1 February 2018 confirmed) | Ch. 15 system-level verification methods and close-out |
| ECSS-Q-30-02 | ECSS, *Failure modes, effects (and criticality) analysis (FMEA/FMECA)* (ECSS-Q-ST-30-02C), 6 March 2009. | https://ecss.nl/standard/ecss-q-st-30-02c-failure-modes-effects-and-criticality-analysis-fmeafmeca/ | Open | 2026-12-01 L | Ch. 9 FMECA as the source of FDIR rules |
| ECSS-AS-50-25 | ECSS, *Adoption Notice of CCSDS 232.0-B-4, TC Space Data Link Protocol* (ECSS-E-AS-50-25C Rev.1), 13 January 2023. | https://ecss.nl/standard/ecss-e-as-50-25c-rev-1-adoption-notice-of-ccsds-232-0-b-4-tc-space-data-link-protocol/ | Open | 2026-12-01 L | Ch. 5 how ECSS adopts the CCSDS link standards (same pattern for 50-21 to 50-26) |

## B. CCSDS recommendations and reports

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| CCSDS-133 | CCSDS, *Space Packet Protocol* (CCSDS 133.0-B-2), Blue Book, Issue 2, June 2020. | https://ccsds.org/Pubs/133x0b2e2.pdf | Open | 2026-12-01 F | Ch. 5 primary header, APIDs, sequence counts; Ch. 6 packet building in software |
| CCSDS-132 | CCSDS, *TM Space Data Link Protocol* (CCSDS 132.0-B-3), Blue Book, Issue 3, October 2021. | https://ccsds.org/Pubs/132x0b3.pdf | Open | 2026-12-01 F | Ch. 5 TM transfer frames, virtual channels, OCF/CLCW; Ch. 12 frame generator in HDL |
| CCSDS-232 | CCSDS, *TC Space Data Link Protocol* (CCSDS 232.0-B-4), Blue Book, Issue 4, October 2021, incl. Technical Corrigendum 1 (October 2023). | https://ccsds.org/Pubs/232x0b4e1c1.pdf | Open | 2026-12-01 F | Ch. 5 TC frame: 5-octet header (§4.1.1), 2-octet optional FECF, 1024-octet maximum (§4.1.2.7); H4 |
| CCSDS-232.1 | CCSDS, *Communications Operation Procedure-1* (CCSDS 232.1-B-2), Blue Book, Issue 2, September 2010. | https://ccsds.org/Pubs/232x1b2e2c1.pdf | Open | 2026-12-03 S (review: PDF fetch blocked; web search confirms CCSDS 232.1-B-2, Issue 2, September 2010 through the BSI EN 16603-50-26 and ECSS-E-AS-50-26C adoption notices) | Ch. 5 FOP-1/FARM-1 state machines; Ch. 11 reliable bulk uplink |
| CCSDS-231 | CCSDS, *TC Synchronization and Channel Coding* (CCSDS 231.0-B-4), Blue Book, Issue 4, July 2021, Editorial Change 1 October 2024. | https://ccsds.org/Pubs/231x0b4e1.pdf | Open | 2026-12-01 F | Ch. 5 CLTU: BCH codeblock 8 octets with 7 information octets, start sequence 2 octets, tail 8 octets; Ch. 12 BCH decoder in HDL; H4 |
| CCSDS-131 | CCSDS, *TM Synchronization and Channel Coding* (CCSDS 131.0-B-5), Blue Book, Issue 5, September 2023. (Issue 6, 131.0-B-6, April 2026, is current and is the issue S8 cites. This volume keeps Issue 5 because its clause numbers and the HDL reference designs of Ch. 12 were read against it; Ch. 5 §5.5.2 says so and marks the clause numbers and the pseudo-randomiser rule as to be confirmed against Issue 6.) | https://ccsds.org/Pubs/131x0b5.pdf | Open | 2026-12-01 F | Ch. 12 ASM, pseudo-randomiser, RS(255,223) encoder as HDL reference designs; Ch. 13 test vectors |
| CCSDS-732 | CCSDS, *AOS Space Data Link Protocol* (CCSDS 732.0-B-5), Blue Book, 2025. | https://ccsds.org/wp-content/uploads/gravity_forms/5-448e85c647331d9cbaf66c096458bdd5/2025/10/732x0b5ec1.pdf | Open | 2026-12-03 S (review: web search finds 732x0b5ec1.pdf on ccsds.org under the 2025/10 upload path; URL updated to it) | Ch. 5 AOS frames for high-rate payload downlink, comparison with TM frames |
| CCSDS-301 | CCSDS, *Time Code Formats* (CCSDS 301.0-B-4), Blue Book, Issue 4, November 2010. | https://ccsds.org/Pubs/301x0b4e1.pdf | Open | 2026-12-01 F | Ch. 7 CUC structure, epochs, P-field; H3 resolution and roll-over |
| XTCE-OMG | Object Management Group, *XML Telemetric & Command Exchange Format (XTCE)*, Version 1.2 (formal specification, October 2018), the schema `sim/tools/generate_xtce.py` writes (namespace `http://www.omg.org/spec/XTCE/20180204`). Version 1.3, July 2025, is the current OMG formal version (G, https://www.omg.org/spec/XTCE); the matching CCSDS 660.0 issue is not confirmed. Replaces the CCSDS-660 entry (CCSDS 660.0-B-2), which the review could not confirm; the chapters no longer cite that number. | https://www.omg.org/spec/XTCE/1.2 | Open | 2026-12-03 S (web search: OMG specification page titled "XTCE — XML Telemetric & Command Exchange Format", version 1.2; year not confirmed, so none is given) | Ch. 2, Ch. 6 the TM/TC database (EOSAT-1 `xtce/eosat1.xml`) as the single source for flight and ground software |
| CCSDS-355 | CCSDS, *Space Data Link Security Protocol* (CCSDS 355.0-B-2), Blue Book, Issue 2, July 2022. | https://ccsds.org/Pubs/355x0b2.pdf | Open | 2026-12-01 F | Ch. 16 SDLS: authentication, encryption, authenticated encryption; Security Header (SPI, optional IV, sequence number, pad length) and Trailer (MAC) |
| CCSDS-350.1 | CCSDS, *Security Threats against Space Missions* (CCSDS 350.1-G-3), Green Book, Issue 3, February 2022. | https://ccsds.org/Pubs/350x1g3.pdf | Open | 2026-12-01 F | Ch. 16 threat catalogue and threat model for EOSAT-1 |
| CCSDS-727 | CCSDS, *CCSDS File Delivery Protocol (CFDP)* (CCSDS 727.0-B-5), Blue Book, Issue 5, July 2020, Editorial Change 1 September 2024. | https://ccsds.org/Pubs/727x0b5e1.pdf | Open | 2026-12-01 F | Ch. 10 file-based downlink and uplink; Ch. 11 image upload as a file (cFS CF app) |

## C. NASA directives, standards, handbooks and reports

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| NPR-7150 | NASA, *NASA Software Engineering Requirements* (NPR 7150.2D), effective 8 March 2022, expires 8 March 2027. | https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7150_002D_ | Open | 2026-12-01 F | Ch. 2 NASA software classes (Appendix D) and requirement set; mapping to ECSS categories |
| NASA-8739.8 | NASA, *Software Assurance and Software Safety Standard* (NASA-STD-8739.8B), document date 8 September 2022. | https://standards.nasa.gov/standard/NASA/NASA-STD-87398 | Open | 2026-12-01 F | Ch. 2 software assurance, safety-critical software determination; Ch. 15 IV&V |
| NASA-SWEHB | NASA, *NASA Software Engineering and Software Assurance Handbook* (NASA-HDBK-2203, Revision C), approved 8 March 2022; online at swehb.nasa.gov. | https://swehb.nasa.gov/ | Open | 2026-12-01 F | Ch. 2 and 15 rationale and guidance for each NPR 7150.2D requirement |
| GOLD | NASA GSFC, *Rules for the Design, Development, Verification, and Operation of Flight Systems* (GSFC-STD-1000 Rev. I, "GOLD Rules"), approved 19 August 2025. | https://standards.nasa.gov/standard/GSFC/GSFC-STD-1000 | Open | 2026-12-03 S (review: web search finds GSFC-STD-1000 Rev I approved PDF on standards.nasa.gov; approval date not re-read) | Ch. 9 safe-hold design rules; Ch. 11 flight software maintenance rules |
| NASA-FM-HB | NASA, *NASA Fault Management Handbook* (NASA-HDBK-1002, Draft 2), 2012, never approved; cited as a draft. | https://www.nasa.gov/wp-content/uploads/2015/04/636372main_NASA-HDBK-1002_Draft.pdf | Open | 2026-12-03 S (review: web search finds the same NASA PDF and the NASA-HDBK-1002 Draft 2012 listing) | Ch. 9 fault-management vocabulary and architecture (flagged as draft in text) |
| SOA-2026 | Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology* (NASA/TP−20260003140), NASA Ames Research Center, 2026, Ch. 8 "Small Spacecraft Avionics", §8.1–8.3, Tables 8-4 to 8-6. | https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf | Open | 2026-12-01 F | Ch. 1 and 4 survey of OBCs, RTOSs (Table 8-6) and FSW frameworks (§8.3.2, Table 8-5: cFS, F Prime, GERICOS, NanoSat MO Framework, Space ROS, RODOS); Ch. 12 rad-tolerant FPGAs/SoCs (Table 8-4); Ch. 10 watchdogs, ECC and scrubbing (§8.2.1) |
| MCDC | Hayhurst, K. J., Veerhusen, D. S., Chilenski, J. J. & Rierson, L. K., *A Practical Tutorial on Modified Condition/Decision Coverage* (NASA/TM-2001-210876), NASA Langley Research Center, May 2001. | https://ntrs.nasa.gov/citations/20010057789 | Open | 2026-12-01 F | Ch. 15 structural coverage criteria, MC/DC worked example on an FDIR decision |
| SFT | Torres-Pomales, W., *Software Fault Tolerance: A Tutorial* (NASA/TM-2000-210616), NASA Langley Research Center, October 2000. | https://ntrs.nasa.gov/citations/20000120144 | Open | 2026-12-01 F | Ch. 14 recovery blocks, N-version programming, checkpointing, design diversity |
| CFS-TRAIN | Geist, E., *Core Flight System Training — cFS Draco* (training module), NASA Goddard Space Flight Center, 19 January 2024, NTRS 20240000217. | https://ntrs.nasa.gov/citations/20240000217 | Open | 2026-12-01 F | Ch. 4 cFS architecture; Appendix E cFS lab |
| MCO | NASA, *Mars Climate Orbiter Mishap Investigation Board Phase I Report*, 10 November 1999. | https://llis.nasa.gov/llis_lib/pdf/1009464main1_0641-mr.pdf | Open | 2026-12-03 S (review: web search finds the same LLIS PDF and the 10 November 1999 NASA release) | Ch. 14 interface/units error in ground software products; Ch. 6 database as interface |
| P10 | Holzmann, G. J., "The Power of Ten — Rules for Developing Safety Critical Code", NASA/JPL Laboratory for Reliable Software (author's PDF; no venue or year printed on the PDF). | https://spinroot.com/gerard/pdf/P10.pdf | Open | 2026-12-01 F | Ch. 14 coding rules (bounded loops, no dynamic allocation after init, assertion density) |

## D. ESA material and accident reports

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| ARIANE501 | ESA, "Ariane 501 — Presentation of Inquiry Board report", Press Release N° 33-1996, 23 July 1996. (The full report PDF at esamultimedia.esa.int has no text layer; cite the press release and quote nothing from the scan.) | https://www.esa.int/Newsroom/Press_Releases/Ariane_501_-_Presentation_of_Inquiry_Board_report | Open | 2026-12-01 F | Ch. 14 reuse without revalidation; unprotected conversion; exception handling that shut down a healthy unit |
| SCHIAPARELLI | ESA, "Schiaparelli landing investigation completed", 24 May 2017. | https://www.esa.int/Science_Exploration/Human_and_Robotic_Exploration/Exploration/ExoMars/Schiaparelli_landing_investigation_completed | Open | 2026-12-01 F | Ch. 14 brief IMU saturation led on-board software to conclude it was below ground; persistence and plausibility checks |
| OPSSAT | ESA, "OPS-SAT in orbit, a stepping stone to smarter space operations" (web article), 20 December 2019. | https://www.esa.int/Enabling_Support/Operations/OPS-SAT_in_orbit_a_stepping_stone_to_smarter_space_operations | Open | 2026-12-03 S (review: web search finds the ESA article at the same URL with the same title) | Ch. 11 and 12 in-flight software and FPGA reconfiguration as an experiment platform |
| SOHO | ESA/NASA, *SOHO Mission Interruption Joint NASA/ESA Investigation Board Final Report*, 1998. | https://soho.nascom.nasa.gov/operations/Recovery/docs/SOHO_final_report.html | Open | 2026-12-03 S (review: web search finds the report at the same URL) | Ch. 9 and 11 modified command sequences, safe-mode interaction with software changes |

## E. Open-source software, frameworks and tool documentation

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| CFS | NASA GSFC, *core Flight System (cFS)* bundle repository, release v7.0.1 (cFE 7.0.1, OSAL 7.0.1), Apache-2.0. v7.0.1 is the last full release; the tag v7.0.2rc1 was on the repository on 2026-12-09 (G). Targets listed: Linux, RTEMS 5 (pc686, GR712), VxWorks 7 (G). | https://github.com/nasa/cFS | Open | 2026-12-01 F | Ch. 4 cFE software bus, OSAL/PSP layering, apps (CI, TO, SCH, HK, HS, LC, SC, MM, CF, CS, DS, FM, MD); Appendix E |
| CFS-ETD | NASA GSFC Engineering and Technology Directorate, "Core Flight System" capability page (40+ missions; OSAL support for Linux, RTEMS, VxWorks, QNX). | https://etd.gsfc.nasa.gov/capabilities/core-flight-system | Open | 2026-12-01 F | Ch. 4 heritage statement and supported operating systems |
| OSAL | NASA, *Operating System Abstraction Layer* repository, Apache-2.0. | https://github.com/nasa/osal | Open | 2026-12-01 F | Ch. 4 OS abstraction as a portability pattern |
| FPRIME | NASA JPL, *F´ (F Prime) flight software framework* repository, Apache-2.0. Release read: v4 series. v4.0.0 was released in August 2025; the releases page showed v4.4.2 (4 November) on a copy of 2026-11-12 (G). The component names of Ch. 4 (CmdDispatcher, CmdSequencer, FpySequencer, EventManager, TlmPacketizer, TlmChan, PrmDb, FileDownlink, FileUplink, ComLogger, DpManager, PosixTime, OsTime, Health, RateGroupDriver under `Svc/`; CfdpManager, TcDeframer, TmFramer, SpacePacketFramer, CcsdsSdlsFramer under `Svc/Ccsds/`) were checked on 2026-12-15 against a clone at commit 4afd8d2 of 2026-12-14. | https://github.com/nasa/fprime | Open | 2026-12-01 F | Ch. 4 components, ports, topologies, rate groups; Appendix E |
| FPRIME-UM | NASA JPL, *F´ User Manual* (online documentation, `latest` at the date checked, v4 series: core constructs, framework, GDS and sequencing, design patterns, build system). | https://fprime.jpl.nasa.gov/latest/docs/user-manual/ | Open | 2026-12-01 F | Ch. 4 and Appendix E lab instructions |
| FPRIME-SSC | Bocchino, R., Canham, T., Watney, G., Reder, L. & Levison, J., "F Prime: An Open-Source Framework for Small-Scale Flight Software Systems", 32nd Annual AIAA/USU Conference on Small Satellites, Utah State University, August 2018. | https://digitalcommons.usu.edu/smallsat/2018/all2018/328/ | Open | 2026-12-01 F | Ch. 4 design rationale of a component framework for small spacecraft |
| FREERTOS-BOOK | FreeRTOS project, *FreeRTOS Kernel Book* (13 chapters, Markdown source; kernel under MIT licence). | https://github.com/FreeRTOS/FreeRTOS-Kernel-Book | Open | 2026-12-01 F | Ch. 3 tasks, queues, semaphores, mutexes and priority inheritance; Ch. 4 RTOS choice |
| RTEMS-DOC | RTEMS Project, *RTEMS documentation* (User Manual, Classic API Guide, BSP and Driver Guide, Software Engineering), release 6.3 listed. | https://docs.rtems.org/ | Open | 2026-12-01 F | Ch. 3–4 RTEMS (EOSAT-1's declared OS, manual/04_obdh.md §2.1); rate-monotonic manager |
| GRLIB | Frontgrade Gaisler, *GRLIB IP Library User's Manual*, version 2026.3, October 2026; core infrastructure under GNU GPL. | https://download.gaisler.com/products/GRLIB/doc/grlib.pdf | Open | 2026-12-01 F | Ch. 12 an open VHDL library containing LEON3 (EOSAT-1's declared processor) and CAN and SpaceWire cores; design-style reference |
| GAISLER | Frontgrade Gaisler, product overview (GR712RC dual-core SPARC; GR716A/B; GR740) | https://www.gaisler.com/ | Open | 2026-12-01 F | Extension E-2 (GR712RC-class LEON3FT); detailed data sheet not fetched (site error) — re-fetch when S6 confirms the part |
| GHDL | GHDL project, *GHDL documentation* (VHDL analyser/compiler/simulator; VHDL-2008, initial VHDL-2019), release 6.1.0 (27 November 2026), GPL-2.0. | https://ghdl.github.io/ghdl/ | Open | 2026-12-01 F | Ch. 12–13 open VHDL simulation for every reference design |
| COCOTB | cocotb project, *cocotb documentation* (Python coroutine co-simulation testbench), BSD licence. | https://docs.cocotb.org/en/stable/ | Open | 2026-12-01 F | Ch. 13 Python testbenches that reuse the simulator's CCSDS code as reference model |
| SBY | YosysHQ, *SymbiYosys (sby) documentation* (bounded and unbounded safety proofs, cover, liveness). | https://symbiyosys.readthedocs.io/en/latest/ | Open | 2026-12-01 F | Ch. 13 formal property checking of FSMs and the watchdog |
| VERILATOR | Snyder, W. et al., *Verilator User's Guide* (devel 5.055), LGPL-3.0 or Artistic-2.0. | https://verilator.org/guide/latest/ | Open | 2026-12-01 F | Ch. 13 fast Verilog simulation and lint |
| RENODE | Antmicro, *Renode documentation* (embedded system emulation; testing API; RISC-V CPU configuration). | https://renode.readthedocs.io/en/latest/ | Open | 2026-12-01 F | Ch. 15 processor-level SIL in continuous integration (LEON3 support not confirmed on the page: open question Q5) |

## F. Incident accounts used for case studies (informal but primary)

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| PATHFINDER | Jones, M., "What really happened on Mars?" (mailing-list account reporting G. Reeves of JPL), 7 December 1997, as hosted for Cornell CS 614. | https://www.cs.cornell.edu/courses/cs614/1999sp/papers/pathfinder.html | Open | 2026-12-01 F | Ch. 3 priority inversion on VxWorks, watchdog resets, fix by enabling priority inheritance by uplinked patch |

## G. Further reading only (closed; no content drawn)

| Key | Citation | Open? | Note |
|---|---|---|---|
| LL73 | Liu, C. L. & Layland, J. W., "Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment", *Journal of the ACM* 20(1), 1973. | Closed | Origin of the rate-monotonic bound; the bound is derived from first principles in Ch. 3, not taken from the paper. Not re-verified in this pass. |
| DO-178C | RTCA, *Software Considerations in Airborne Systems and Equipment Certification* (DO-178C), 2011. | Closed | Mentioned once for context on MC/DC; nothing drawn. Not re-verified in this pass. |

## Count

Verified entries in sections A–F: 67 (A 24, B 12, C 11, D 4, E 15, F 1, with GAISLER counted although its
data sheet is pending). 55 were fetched or list-confirmed on 2026-12-01 (F or L); 12 rely on earlier-volume
verification (R) and are marked for re-fetch.

## Searched for and not yet found (do not cite until found)

- A SmallSat or NTRS paper describing the cFS community (McComas et al.): not located this pass.
- MIT OCW 16.35 *Real-Time Systems and Software*: the course URL tried returned a site error.
- NASA-GB-8719.13 *NASA Software Safety Guidebook*: standards.nasa.gov page returned a site error.
- A public, downloadable data sheet for the GR712RC and for a rad-tolerant FPGA (RTG4 or PolarFire): to be
  fetched once S6 confirms the parts.
- CCSDS 732.1-B (USLP) and CCSDS 352.0-B (cryptographic algorithms): URLs tried failed; needed for Ch. 5 and 16.

<!-- merged-review-2026-12-03 -->

---

# Sources added during drafting

Only Chapter 7 added a source (IERS-LS); every other chapter cites keys already listed above.

## Chapter 7

*Merged from `analysis/SOURCES_ch07.md` in the 2026-12-03 review (the per-chapter file is kept). Finding identifiers are given in their final form (Appendix F, Table F.2); extensions X-ch05-1/2 became E-10/E-11.*

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| IERS-LS | IERS Earth Orientation Centre (Paris Observatory), *Leap_Second.dat*: TAI − UTC from 1972, "Updated through IERS Bulletin 72 issued in July 2026", file expires 28 June 2027. | https://hpiers.obspm.fr/iers/bul/bulc/Leap_Second.dat | Open | 2026-12-01 F (downloaded; entries from 1999: 32 s; 2006-01-01 33; 2009-01-01 34; 2012-07-01 35; 2015-07-01 36; 2017-01-01 37). Cross-checked against IANA tzdb `leap-seconds.list` (https://data.iana.org/time-zones/tzdb/leap-seconds.list), same values. | Ch. 7 §7.2.3: five leap seconds since the EOSAT-1 wire epoch; TAI − UTC 32 s at the epoch; J2000.0 TT = 11:58:55.816 UTC (S7-DR-17) |

No other new references: every other citation in Chapters 5–8 uses a key already in SOURCES.md (CCSDS-133, -132,
-232, -232.1, -231, -131, -732, -301, -660; ECSS-PUS, ECSS-OBCP, ECSS-E-70-11, ECSS-E-70-31, ECSS-AS-50-25; SOA-2026;
MCO). Facts about the CCSDS first-header-pointer values (132.0-B-3 §4.1.2.7.6.4–5, master channel frame count
§4.1.2.5) and the BCH codeblock (231.0-B-4 §3.2–3.4: parity complemented, filler bit zero, fill 0x55, tail
C5C5C5C5C5C5C579) were re-read from the CCSDS PDFs on 2026-12-01.

## Sources added on 2026-12-15 (GenCube review pass)

Added for Ch. 4 §4.1.4, §4.2.4, §4.6 to §4.9 and Ch. 15 §15.6.5. Status **G** as defined at the head of this file.

| Key | Full citation | URL | Open? | Checked | Supports |
|---|---|---|---|---|---|
| GC-SURVEY | GenCube project (F. Newland), research note 09, *Unit command and telemetry protocols, and how hard a common flight software is*, 15 December 2026. Unpublished project note; it lists each open driver and public document read, with a confirmed or unconfirmed mark per value. | held with the GenCube project files; no public URL yet | Not yet published | 2026-12-15 (read in full for this pass) | Ch. 4 Table 4.4 (families and the 37/26/20 counts), Table 4.5 (class interfaces), Table 4.6 and the transaction patterns, the 80 to 90 per cent estimate (an assumption), target tiers; Ch. 15 §15.6.5 |
| GENCUBE | GenCube, open CubeSat product-line tool by the author, MIT licence, version 0.1.0 in development; protocol record schema `gencube.protocol/1`, class interfaces and transaction patterns under `data/protocols/`. | not yet published | Open (MIT) | 2026-12-15 (record `data/protocols/units/synthetic.cmd-antenna-release.yaml` read) | Ch. 4 Listing 4.1 |
| FPRIME-PLAT | NASA JPL, *F´ supported platforms* page. | https://fprime.jpl.nasa.gov/platforms | Open | 2026-11-12 G | Ch. 4 §4.1.2, §4.1.4 platform list; GR712RC planned |
| FPRIME-DRV | NASA JPL, *F´ documentation, How-To: Develop a Device Driver* (application-manager-driver pattern; ImuManager example for an MPU6050 on I2C). | https://github.com/nasa/fprime (`docs/how-to/develop/develop-device-driver.md`) | Open | 2026-12-15 (clone at commit 4afd8d2 of 2026-12-14 inspected) | Ch. 4 §4.8 bus driver and device manager split |
| ZEPHYR-REL | Zephyr Project, *Releases* page: 4.5.0 released 28 October 2026; LTS 3.7.0, July 2024. | https://docs.zephyrproject.org/latest/releases/index.html | Open | 2026-12-15 G | Ch. 4 §4.1.2 |
| LIBCSP | libcsp project, *CubeSat Space Protocol* library, MIT licence; `src/csp_id.c` (develop branch): CSP 1 with 5-bit addresses and 6-bit ports, CSP 2 with 14-bit addresses and 6-bit ports. The CAN fragmentation identifier layout was not retrieved. | https://github.com/libcsp/libcsp | Open | 2026-12-15 G | Ch. 4 §4.2.4, §4.9 |
| LIBPARAM | Space Inventor, *libparam* parameter system over CSP, MIT licence; `include/param/param.h` flags PM_CONF, PM_TELEM, PM_HWREG, PM_ERRCNT, PM_SYSINFO. | https://github.com/spaceinventor/libparam | Open | 2026-12-15 (clone with last commit 2026-08-31 inspected) | Ch. 4 §4.9 parameter table |
| NOS3 | NASA, *NASA Operational Simulator for Small Satellites (NOS3)*, NASA Open Source Agreement 1.3; component repositories under nasa-itc, including `sample` (`fsw/shared/sample_device.h`: header 0xDEAD, trailer 0xBEEF, commands 0x00 to 0x03, 9-octet command; `fsw/cfs`, `fsw/fprime`, `sim`). | https://github.com/nasa/nos3 ; https://github.com/nasa-itc/sample | Open | 2026-12-15 (clones with last commit 2026-10-30 inspected) | Ch. 4 §4.2.4, §4.7; Ch. 15 §15.6.5 |
| KUBOS | KubOS Preservation Group, *KubOS* (community fork), Apache-2.0; last commit 2022-04-14 on the clone; hardware service outline (`docs/ecosystem/services/service-outline-guide.rst`); a power-system driver whose comments record an inter-command delay found by test. | https://github.com/KubOS-Preservation-Group/kubos | Open | 2026-12-15 G | Ch. 4 §4.2.4, §4.6, §4.7 |
| EIVE | University of Stuttgart, Institute of Space Systems, *EIVE on-board software* (built on FSFW), Apache-2.0. Only the repository front page and one header could be read; FSFW class details not re-read. | https://egit.irs.uni-stuttgart.de/eive/eive-obsw | Open | 2026-12-15 G | Ch. 4 §4.2.4 |
| SUCHAI | Space and Planetary Exploration Laboratory, University of Chile, *SUCHAI Flight Software*, GPL-3.0; flown since June 2017; Linux, FreeRTOS and NanoMind A3200 targets; uses libcsp. | https://github.com/spel-uchile/SUCHAI-Flight-Software | Open | 2026-12-15 G | Ch. 4 §4.2.4 |
| SAVOIR | ESA, *SAVOIR documents* page: "Standardisation of AOCS Sensors and Actuators Functional Interface" (SAVOIR-SAFI) and generic specifications; distribution through the European Space Software Repository to ESA member states. Documents themselves not read. | https://savoir.estec.esa.int/SAVOIRDocuments.htm | Titles open; documents restricted | 2026-12-15 G | Ch. 4 §4.7 |
| PYCUBED | PyCubed project, *software* repository (SAMD51, CircuitPython). | https://github.com/pycubed/software | Open | 2026-12-15 G | Ch. 4 §4.1.4 |
| PROVES | PROVES Kit, *fprime-proves* and *pysquared* repositories (RP2040). | https://github.com/proveskit | Open | 2026-12-15 G | Ch. 4 §4.1.4 |
| ACUBESAT-OBC | AcubeSAT, *OBC software* (ATSAMV71, FreeRTOS), last commit 2025-11-01. | https://gitlab.com/acubesat/obc/obc-software | Open | 2026-12-15 G | Ch. 4 §4.1.4 |
| ORESAT-C3 | Portland State Aerospace Society, *oresat-c3-software* (Octavo module, Debian, Python), GPL-3.0. | https://github.com/oresat/oresat-c3-software | Open | 2026-12-15 G | Ch. 4 §4.1.4; CANopen object dictionaries generated from per-card configuration (§4.6) |
| C2A-AOBC | Intelligent Space Systems Laboratory, University of Tokyo, *c2a-aobc* attitude-control module, MIT licence, last commit 2024-12-13; driver sizes 214 (digital sun sensor) to 2 399 lines (star tracker). | https://github.com/ut-issl/c2a-aobc | Open | 2026-12-15 G | Ch. 4 §4.8 |

Not confirmed in this pass, and marked in the text: whether ECSS-E-ST-50-15C requires or only offers its CANopen layer (Ch. 4 §4.4.2); the clause numbers and pseudo-randomiser rule of CCSDS 131.0-B-6 (Ch. 5 §5.5.2); the CCSDS issue matching XTCE 1.3 (Ch. 6 §6.7); vendor terms on passing on interface documents (Ch. 4 §4.6); the amateur-satellite encoding rule (Ch. 16 §16.6; IARU information paper, https://www.iaru.org/wp-content/uploads/2019/12/short_info_paper.pdf, read by GenCube research note 02 only).

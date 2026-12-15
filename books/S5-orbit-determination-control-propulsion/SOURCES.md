# S5 — Sources

Volume S5, *Orbit Determination, Orbit Control and Propulsion*. Every entry below was looked up on
2026-12-01 and its title, authors or issuing body, year and identifier were confirmed against the page
named in the URL field. "Checked by" says how: **fetch** = the URL itself was read on 2026-12-01;
**listing** = the exact title, number and date were confirmed in the publisher's own catalogue entry
returned by a search on 2026-12-01 (the document itself was not opened). Open = free to read (ECSS after
free registration counts as open, per the drafting brief). Closed sources appear only in the
"Further reading" section and nothing is drawn from them.

Keys are used in `PLAN.md`. Section numbers quoted in "Supports" are the ones the drafting pass must
re-read before citing; where the fetch confirmed a specific statement, the statement is given.

## A. Standards, regulations and guidelines

**[ECSS-E-35]** ECSS, *Space engineering — Propulsion general requirements*, ECSS-E-ST-35C Rev.1, ESA-ESTEC
Requirements and Standards Division, 6 March 2009.
URL: https://ecss.nl/standard/ecss-e-st-35c-rev-1-propulsion-general-requirements/ — open (registration) — checked 2026-12-01 (listing); listing page fetched in review 2026-12-03 (title, number and date 6 March 2009 confirmed).
Supports: propulsion system requirements and verification structure (Ch 12, 13, 16).

**[ECSS-E-35-01]** ECSS, *Space engineering — Liquid and electric propulsion for spacecraft*, ECSS-E-ST-35-01C,
15 November 2008.
URL: https://ecss.nl/standard/ecss-e-st-35-01c-liquid-and-electric-propulsion-for-spacecraft/ — open (registration) — checked 2026-12-01 (listing); listing page fetched in review 2026-12-03 (title, number and date 15 November 2008 confirmed).
Supports: monopropellant and electric propulsion design, test and verification requirements (Ch 13, 14, 16).

**[ECSS-E-32-02]** ECSS, *Space engineering — Structural design and verification of pressurized hardware*,
ECSS-E-ST-32-02C Rev.2, 15 October 2025 (supersedes Rev.1 of 15 November 2008).
URL: https://ecss.nl/standard/ecss-e-st-32-02c-rev-2-structural-design-and-verification-of-pressurized-hardware-15-november-2008/ — open (registration) — checked 2026-12-01 (listing).
Supports: MEOP, proof and burst factors, leak-before-burst, pressure-vessel verification for the EOSAT-1 tank (Ch 13, 16; EOSAT1_EXTENSIONS X6).
Full text read 2026-12-01 (https://ecss.nl/wp-content/uploads/2025/10/ECSS-E-ST-32-02C-Rev.2(15October2025).pdf, first 100 000 of about 237 000 characters; the PDF and the listing page title were re-confirmed in review on 2026-12-03). Confirmed in the text: §3.2.36 pressure-vessel definition (stored energy ≥ 19 310 J, or pressure ≥ 0.69 MPa, or ≥ 0.10 MPa where release would be hazardous); §§3.2.14, 3.2.41 proof and design burst pressures as factor × MDP; §3.1b MDP and MEOP definitions taken from ECSS-E-ST-32; Table 4-1 (unmanned): PV proof 1.25 / burst 1.5, PS 1.1 / 1.25, lines and fittings < 38 mm 1.5 / 4.0, ≥ 38 mm 1.5 / 2.5, other pressure components 1.5 / 2.5; §4.3.1 j_proof = (1 + j_burst)/2 for j_burst < 2.0; §4.2.1 allowable leak and permeation rates established by analysis; §4.3.2.1 LBB demonstrated by analysis or test; §4.3.2.3 all hardware: initial NDT, proof test, leak test, final NDT. Used in Ch 13 (S5-DR-11), Ch 15 (S5-DR-13), Ch 16 and Appendix D.

**[ECSS-E-10-04]** ECSS, *Space engineering — Space environment*, ECSS-E-ST-10-04C Rev.1, 15 June 2020.
URL: https://ecss.nl/standard/ecss-e-st-10-04c-rev-1-space-environment-15-june-2020/ — open (registration) — checked 2026-12-01 (fetch).
Supports: neutral atmosphere and solar-activity models to be used for drag and lifetime analysis (Ch 3, 5, 15). The fetch confirmed the record; the model clauses are to be read in the PDF during drafting.

**[ECSS-U-AS-10]** ECSS, *Adoption Notice of ISO 24113: Space systems — Space debris mitigation requirements*,
ECSS-U-AS-10C Rev.2, 9 February 2024 (replaces Rev.1 of 3 December 2019).
URL: https://ecss.nl/standard/ecss-u-as-10c-rev-2-adoption-notice-of-iso-24113-space-systems-space-debris-mitigation-requirements-9-february-2024/ — open (registration) — checked 2026-12-01 (fetch).
Supports: disposal and passivation requirements as applied in ECSS projects (Ch 15, 16).

**[CCSDS-ODM]** CCSDS, *Orbit Data Messages*, CCSDS 502.0-B-3, Blue Book, Issue 3, April 2023 (also ISO 26900:2024).
URL: https://ccsds.org/publications/bluebooks/ — open — checked 2026-12-01 (listing; issue confirmed by TraCSS-Spec-004, which cites CCSDS 502.0-B-3).
Supports: OPM, OMM, OEM and OCM formats for sharing EOSAT-1 ephemerides and manoeuvre plans (Ch 8, 11).

**[CCSDS-TDM]** CCSDS, *Tracking Data Message*, CCSDS 503.0-B-2, Blue Book, Issue 2, June 2020, with Technical
Corrigendum 1, October 2021.
URL: https://ccsds.org/Pubs/503x0b2c1.pdf (CCSDS master PDF, Issue 2 with Technical Corrigendum 1 of October 2021) — open — checked 2026-12-01 (fetch of a mirror) and 2026-12-03 (master PDF downloaded and its title page read in review; the earlier mirror URL now returns 404).
Supports: range, Doppler and angle measurement records used as OD inputs (Ch 6, 7).

**[CCSDS-NDMXML]** CCSDS, *XML Specification for Navigation Data Messages*, CCSDS 505.0-B-2, Issue 2, May 2021.
URL: as [CCSDS-TDM] — open — checked 2026-12-01 (fetch).
Supports: machine-readable exchange of ODM/TDM/CDM (Ch 8, 11).

**[CCSDS-CDM]** CCSDS, *Conjunction Data Message*, CCSDS 508.0-B-1, Blue Book, Issue 1, June 2013, incorporating
Technical Corrigendum 2, October 2021.
URL: https://ccsds.org/publications/bluebooks/entry/3064/ — open — checked 2026-12-01 (fetch).
Supports: CDM content (TCA, miss distance, relative state, covariances, Pc) (Ch 11).

**[IADC-2025]** IADC, *IADC Space Debris Mitigation Guidelines*, IADC-02-01 Rev. 4, January 2025, reproduced as
UN document A/AC.105/C.1/2025/CRP.9.
URL: https://www.unoosa.org/res/oosadoc/data/documents/2025/aac_105c_12025crp/aac_105c_12025crp_9_0_html/AC105_C1_2025_CRP09E.pdf — open — checked 2026-12-01 (fetch).
Supports: §5.3.2 LEO residual lifetime "as short as practicable" and at most 25 years, disposal success probability at least 90 % (goal 99 %); §5.2.1 passivation of propulsion and pressurant systems (Ch 15, 16).

**[FCC-22-74]** FCC, *Space Innovation; Mitigation of Orbital Debris in the New Space Age*, Second Report and Order,
FCC 22-74, IB Docket Nos. 22-271 and 18-313, adopted 29 September 2022.
URL: https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf — open — checked 2026-12-01 (fetch).
Supports: 47 CFR §25.283(e) five-year post-mission disposal for LEO, end of mission defined by loss of collision-avoidance capability, applies to satellites launched after 29 September 2024 (Ch 15).

**[ISED-SMSE-009-26]** ISED, *Decision on Changes to Licensing Requirements and Conditions of Licence for Space
Debris Mitigation*, SMSE-009-26, Innovation, Science and Economic Development Canada, April 2026.
URL: https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/2486 — open — checked 2026-12-01 (fetch).
Supports: Decision D10, LEO de-orbit no later than five years after end of operational life; D13 keeps 25 years for MEO/HEO (Ch 15). EOSAT-1 is the Canadian-licensed case.
Added 2026-12-15: Table 15.1 and §15.4 (D1, D4–D9, D11, D14–D16, D18, D19) and §11.5.1 (D1, D2, D4–D8), taken through L1 Table 12.2, whose author read the decision text on 2026-12-01; not re-fetched in this pass. D15 (propulsion above a 600 km apogee) and the waiver decision recorded in the series research as D20 are marked in the text as to be confirmed against the decision text.

**[NASA-STD-8719.14]** NASA, *Process for Limiting Orbital Debris*, NASA-STD-8719.14C, 5 November 2021.
URL: https://standards.nasa.gov/standard/NASA/NASA-STD-871914 — open — checked 2026-12-01 (fetch).
Supports: US civil disposal, passivation and casualty-risk requirements, the method behind DAS (Ch 15).

**[CDS-14.1]** Cal Poly CubeSat Program, *CubeSat Design Specification (1U–12U)*, CP-CDS-R14.1, Rev. 14.1, February 2022.
URL: https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf — open — checked 2026-12-01 (fetch).
Supports: §2.1.3 propulsion designed, integrated and tested per AFSPCMAN 91-710 Vol. 3; §2.1.4 at least three inhibits to propulsion activation; §2.1.6 hazardous materials (Ch 16).

**[18SDS-SFS]** 18th and 19th Space Defense Squadrons, *Spaceflight Safety Handbook for Satellite Operators*,
Version 1.7, April 2023.
URL: https://www.space-track.org/documents/SFS_Handbook_For_Operators_V1.7.pdf — open — checked 2026-12-01 (fetch).
Supports: screening service, ephemeris and manoeuvre-notification formats, LEO emergency-reportable criteria (TCA ≤ 3 days, miss ≤ 1 km, Pc ≥ 1e-4) (Ch 11).

**[TraCSS-OMM]** NOAA Office of Space Commerce, *Specifications on Orbit Mean-Elements Message Data Format for
Traffic Coordination System for Space (TraCSS)*, TraCSS-Spec-004, Release 1.2, 8 October 2025.
URL: https://www.space.commerce.gov/wp-content/uploads/2026/01/TraCSS-Spec-004-v1.2_OMM.pdf — open — checked 2026-12-01 (fetch).
Supports: OMM as the successor to TLE distribution, Alpha-5 catalogue numbers (letters A–Z without I and O for 10–33, numbers 100 000–339 999), and the specification's wording that the messages are "not recommended for assessing mutual physical or electromagnetic interference" and not suited to starting a numerical integration (Ch 6, 8, 11; wording read 2026-12-01; Ch 11 paraphrase tightened in review 2026-12-03).

**[GPS-SPS-PS]** US DoD CIO, *Global Positioning System Standard Positioning Service Performance Standard*, 5th edition, April 2020.
URL: https://www.gps.gov/sites/default/files/2025-07/2020-SPS-performance-standard.pdf — open — checked 2026-12-01 (fetch) and 2026-12-03 (review: the old path https://www.gps.gov/technical/ps/2020-SPS-performance-standard.pdf now returns 404; the PDF at the new path was downloaded and Table 3.4-1 read: SIS URE 7.0 m 95 % over all AODs, 3.8 m at zero AOD, 9.7 m at any AOD; URRE 0.006 m/s 95 %; note 3 states 7.0 m 95 % is equivalent to 3.6 m RMS).
Supports: signal-in-space user range error definitions and accuracy standards (Tables 3.4-1 and 3.4-2) for the GNSS measurement model (Ch 6).

**[ECSS-M-10]** ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1,
ESA-ESTEC Requirements and Standards Division, 6 March 2009.
URL: https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/ — open (registration) —
checked 2026-12-01 (listing for Rev.1; the phase and review content was read in the fetched text of the
original issue, ECSS-M-ST-10C of 31 July 2008, https://ecss.nl/wp-content/uploads/standards/ecss-m/ECSS-M-ST-10C31July2008.pdf);
listing page fetched again in review 2026-12-03 (title, number and date confirmed).
Supports: project phases 0–F and their reviews: MDR (end of 0), PRR (end of A), SRR (during B) and PDR (end of B),
CDR (end of C), QR (during D), AR and ORR (end of D), FRR, LRR, CRR and ELR (phase E), MCR (end of F) (Ch 1 §1.2,
Figure 1.1). Merged from `analysis/SOURCES_ch01.md`.

**[IERS-BULC]** IERS Earth Orientation Centre (Paris Observatory), *Leap_Second.dat*, TAI − UTC table updated
through IERS Bulletin C 72 (July 2026), file expiring 28 June 2027.
URL: https://hpiers.obspm.fr/iers/bul/bulc/Leap_Second.dat — open — checked 2026-12-01 (file downloaded and read)
and 2026-12-03 (review: header "Updated through IERS Bulletin 72 issued in July 2026", expiry 28 June 2027 and last
entry 1 January 2017, TAI − UTC = 37 s, confirmed).
Supports: the leap-second dates and TAI − UTC values 1972–2017 typed into figures/scripts/fig_s5_02_3_timescales.py;
TAI − UTC = 37 s since 1 January 2017 with no leap second announced to the file's expiry (Ch 2 §2.4.1, Figure 2.3).
Merged from `analysis/SOURCES_ch02.md`.

**[GAC-ECL-GUIDE]** Global Affairs Canada, *A Guide to Canada's Export Control List*.
URL: https://www.international.gc.ca/trade-commerce/controls-controles/ecl-lec/export_control_list-guide-liste_exportation_controlee_2024.aspx?lang=eng (January 2024 edition, archived; the edition in force was not confirmed) — open — read in part for the series research in December 2026 (research note 04 §5.1); entries 1-9.A.4 to 1-9.A.11 not read.
Supports: named in Ch 13 §13.7, Ch 14 §14.8.1 and Ch 6 §6.2.4 as the document against which the export status of an electric thruster and of a GNSS receiver is to be confirmed. No statement of the book rests on its unread entries.

**[PSPC-5504]** Public Services and Procurement Canada, Controlled Goods Program, *Item 5504 of Group 5: schedule guidance*.
URL: https://www.canada.ca/en/public-services-procurement/services/industrial-security/controlled-goods/what-are-controlled-goods/guide-schedule-defence-production-act/item-5504-group-5-schedule-guidance.html — open — page modified 26 November 2026; read for the series research (note 04 §5.1); the guidance tables were not read.
Supports: named in Ch 13 §13.7 as the document that settles which sub-entries of item 5504 the domestic schedule keeps.

**[SPX-RPUG]** Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026.
URL: https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf — open (free download; copyright SpaceX) — read for the series research (note 03) and for S1 on 2026-12-01; not re-fetched in this pass.
Supports: the launch provider's definition of a pressure vessel, more than 20 000 J stored energy or MEOP above 100 psid, §5.5 (Ch 16, §16.2), marked to be confirmed against the issue in force.

## B. NASA and ESA handbooks, reports and data

**[NASA-CA-HB]** Krage, F. J., *NASA Spacecraft Conjunction Assessment and Collision Avoidance Best Practices
Handbook*, Volume 1, NASA/SP-20205011318/REV2-VOL1, NASA, August 2026.
URL: https://ntrs.nasa.gov/citations/20260000453 — open — checked 2026-12-01 (fetch).
Supports: CA process, Pc thresholds (1e-4, mitigation to ~1.5 orders lower), ephemeris sharing, screening of manoeuvres (Ch 11). Same edition as O1 cites.

**[NAV-BP]** Carpenter, J. R. and D'Souza, C. N., *Navigation Filter Best Practices*, NASA/TP-2018-219822, NASA, 2018.
URL: https://ntrs.nasa.gov/citations/20180003657 — open — checked 2026-12-01 (fetch).
Supports: EKF/UKF design, process noise, consider covariance, filter consistency tests (NEES/NIS), batch vs sequential practice (Ch 7, tools/odkit validation).

**[SST-SOA-4]** NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*,
Chapter 4 "In-Space Propulsion", NASA Ames Research Center, edition dated 7 May 2026.
URL: https://www.nasa.gov/smallsat-institute/sst-soa/in-space-propulsion/ — open — checked 2026-12-01 (fetch).
Supports: survey of CubeSat chemical and electric propulsion; ECAPS HPGP family; EP thrust-to-power generally below 75 mN/kW (Ch 12–14).

**[SST-SOA-5]** As above, Chapter 5 "Guidance, Navigation and Control", §5.2.10 GPS receivers and Table 5-10.
URL: https://www.nasa.gov/smallsat-institute/sst-soa/guidance-navigation-and-control/ — open — checked 2026-12-01 (fetch).
Supports: small-spacecraft GNSS receivers (e.g. SkyFox Labs piNAV-NG, 10 m, 24 g, 0.124 W; Space Inventor GNSS-3, 2 m CEP; SSTL SGR-Ligo, 5 m), on-board OD with GPS or uploaded tracking (Ch 6; X2).

**[SST-SOA-13]** As above, Chapter 13 "Deorbit Systems", §13.3.1 and Table 13-2.
URL: https://www.nasa.gov/smallsat-institute/sst-soa/deorbit-systems/ — open — checked 2026-12-01 (fetch).
Supports: flown drag sails with areas, masses and outcomes: CanX-7 (3.6 kg 3U, ~4 m², ~700 km SSO, deployed May 2017, re-entered April 2022), InflateSail (3.2 kg, ~10 m², 72 days), NanoSail-D2, Icarus, ARTICA, dragNET, Exo-Brake (Ch 15; tools/lifetime benchmark).

**[DAS]** NASA Orbital Debris Program Office, *Debris Assessment Software* (DAS) 3.2.7, updated 10 April 2026, NASA Software Catalog MSC-26690-1.
URL: https://orbitaldebris.jsc.nasa.gov/mitigation/debris-assessment-software.html — open (software usage agreement) — checked 2026-12-01 (fetch).
Supports: compliance checks against NASA-STD-8719.14C incl. post-mission lifetime; cross-check for tools/lifetime (Ch 15).

**[GMAT-MATH]** Hughes, S., *General Mission Analysis Tool (GMAT) Mathematical Specifications*, NASA Goddard Space Flight Center, 2007 (NTRS 20080031744).
URL: https://ntrs.nasa.gov/citations/20080031744 — open — checked 2026-12-01 (fetch).
Supports: force models (geopotential, drag, SRP, third body), integrators, coordinate systems (Ch 2, 3; tools/orbitdyn).

**[GMAT-SW]** NASA, *General Mission Analysis Tool (GMAT)*, open-source software, Apache-2.0 licence, repository nasa/GMAT.
URL: https://github.com/nasa/GMAT — open — checked 2026-12-01 (fetch).
Supports: independent propagation and estimation runs used as validation cases for tools/orbitdyn and tools/odkit (Ch 3, 7, App. C).

**[CARA-SDK]** NASA Conjunction Assessment Risk Analysis team, *CARA Analysis Tools* (SDK, MATLAB), NASA Open Source Agreements, repository nasa/CARA_Analysis_Tools.
URL: https://github.com/nasa/CARA_Analysis_Tools — open — checked 2026-12-01 (fetch).
Supports: reference Pc implementations and their theory documents; validation cases for the volume's Pc examples (Ch 11).

**[DSN-214]** Jet Propulsion Laboratory, *Pseudo-Noise and Regenerative Ranging*, DSN Telecommunications Link Design Handbook 810-005, Module 214, Rev. B, 17 July 2019 (JPL D-19379).
URL: https://deepspace.jpl.nasa.gov/dsndocs/810-005/214/214B.pdf — open — checked 2026-12-01 (fetch).
Supports: PN ranging principle, ambiguity, error sources (station calibration dominant) — the radiometric measurement chapter (Ch 6).

**[GPIM]** NASA, *Green Propellant Infusion Mission (GPIM)*, mission page (launched 25 June 2019 on Falcon Heavy).
URL: https://www.nasa.gov/mission/green-propellant-infusion-mission-gpim/ — open — checked 2026-12-01 (fetch).
Supports: flight demonstration of a non-toxic monopropellant system (Ch 13).

**[ESA-SER-2025]** ESA Space Debris Office, *ESA Space Environment Report 2025*, published 1 April 2025.
URL: https://www.esa.int/Space_Safety/Space_Debris/ESA_Space_Environment_Report_2025 — open — checked 2026-12-01 (fetch).
Supports: ~40 000 tracked objects; near 550 km threatening debris now comparable in number to active satellites; disposal-compliance rates (Ch 1, 11, 15).

**[ESA-ZDC]** ESA, *The Zero Debris Charter*, 1 November 2023.
URL: https://www.esa.int/Space_Safety/Clean_Space/The_Zero_Debris_Charter — open — checked 2026-12-01 (fetch).
Supports: context for disposal targets beyond the 5-year rules (Ch 15).

**[ESA-SDUP]** ESA Space Debris User Portal (DRAMA, MASTER, DISCOSweb).
URL: https://sdup.esoc.esa.int/ — open (registration; DISCOSweb restricted) — checked 2026-12-01 (fetch).
Supports: DRAMA lifetime/compliance tool as an alternative cross-check to DAS (Ch 15).

**[ESA-AEOLUS]** ESA, "ESA spacecraft dodges large constellation", 3 September 2019.
URL: https://www.esa.int/Space_Safety/ESA_spacecraft_dodges_large_constellation — open — checked 2026-12-01 (fetch).
Supports: case study: Pc threshold 1e-4, Pc reached ~1e-3, 350 m raise, burns half an orbit before TCA (Ch 11).

**[S2-MISSION]** ESA/Copernicus, *Sentinel-2 Mission* (SentiWiki).
URL: https://sentiwiki.copernicus.eu/web/s2-mission — open — checked 2026-12-01 (fetch).
Supports: repeat-ground-track SSO example: 786 km, 98.62°, 10:30 LTDN, 10-day/143-orbit repeat, ±2 km ground-track deadband (Ch 4, 10).

**[EP-GOEBEL]** Goebel, D. M. and Katz, I., *Fundamentals of Electric Propulsion: Ion and Hall Thrusters*, JPL Space Science and Technology Series, Jet Propulsion Laboratory, California Institute of Technology, March 2008.
URL: https://descanso.jpl.nasa.gov/SciTechBook/series1/Goebel__cmprsd_opt.pdf — open — checked 2026-12-01 (fetch).
Supports: rocket equation, thrust and power relations, gridded ion and Hall physics (Ch 12, 14).

## C. Open papers and course material

**[VALLADO-2006]** Vallado, D. A., Crawford, P., Hujsak, R. and Kelso, T. S., "Revisiting Spacetrack Report #3", AIAA 2006-6753, AIAA/AAS Astrodynamics Specialist Conference, 2006.
URL: https://celestrak.org/publications/AIAA/2006-6753/ — open — checked 2026-12-01 (fetch).
Supports: the reference SGP4 code and its verification cases; mean elements; TEME frame (Ch 8; tools/orbitdyn validation).

**[KELSO-GP]** Kelso, T. S., "A New Way to Obtain GP Data (aka TLEs)", CelesTrak, 27 May 2020, updated 3 September 2025.
URL: https://celestrak.org/NORAD/documentation/gp-data-formats.php — open — checked 2026-12-01 (fetch).
Supports: TLE format limits (5-digit catalogue numbers, 2-digit year), move to OMM (Ch 8).

**[MSIS-2.0]** Emmert, J. T., Drob, D. P., Picone, J. M., Siskind, D. E., Jones, M., Mlynczak, M. G., et al., "NRLMSIS 2.0: A whole-atmosphere empirical model of temperature and neutral species densities", *Earth and Space Science* 7, e2020EA001321, 2020. DOI 10.1029/2020EA001321.
URL: https://swxtrec.github.io/pymsis/ (citation as given by the model's distribution; publisher page not readable by the fetch tool) — open access — checked 2026-12-01 (fetch of the citing page).
Supports: density model for drag and lifetime; the sim's NRLMSIS cross-check in prop.yaml (Ch 3, 5).

**[MSIS-2.1]** Emmert, J. T., Jones, M., Siskind, D. E., Drob, D. P., Picone, J. M., Stevens, M. H., et al., "NRLMSIS 2.1: An empirical model of nitric oxide incorporated into MSIS", *J. Geophys. Res.: Space Physics* 127, e2022JA030896, 2022.
URL: as [MSIS-2.0] — open access — checked 2026-12-01 (fetch of the citing page).
Supports: current MSIS version used by prop.yaml's cross-check (Ch 5).

**[TUMMALA-2017]** Tummala, A. R. and Dutta, A., "An Overview of Cube-Satellite Propulsion Technologies and Trends", *Aerospace* 4(4), 58, 2017 (CC BY 3.0).
URL: https://www.mdpi.com/2226-4310/4/4/58 — open — checked 2026-12-01 (fetch).
Supports: survey of CubeSat propulsion families and flown systems (Ch 12–14).

**[RAFALSKYI-2021]** Rafalskyi, D., Martínez Martínez, J., Habl, L., Zorzoli Rossi, E., Proynov, P., Boré, A., Baret, T., Poyet, A., Lafleur, T., Dudin, S. and Aanesland, A., "In-orbit demonstration of an iodine electric propulsion system", *Nature* 599(7885), 411–415, 2021, DOI 10.1038/s41586-021-04015-y; open access under CC BY 4.0 (PMC8599014).
URL: https://www.nature.com/articles/s41586-021-04015-y and https://pmc.ncbi.nlm.nih.gov/articles/PMC8599014 — open — checked 2026-12-01 (fetch); re-checked 2026-12-04 (author list and issue via RePEc/IDEAS; values below read in the PMC full text).
Supports: EOSAT-1's iodine thruster baseline (Ch 1, 9–16): nominal 0.8 mN at 55 W; thrust-locked N1 mode 0.8 mN with a 60 W limit; reduced mode 0.35 mN at 50 W; typical mass flow 0.07 mg/s; 5500 N s ≈ 1500 h; tank 80–100 °C with 2–6 kPa of iodine; about 10 min of cold-start heating; about 12 mg lost before thrust per start; 800–1300 V across the grids; divergence 10–15°; mass utilisation about 60 % (iodine) against 40 % (xenon); neutraliser life 3600 h; ground qualification 120 h over 109 on–off cycles; Beihangkongshi-1, 12U, launched 6 November 2020; firings of 80–90 min raising the orbit by 200–400 m; iodine deposits in the orifice when the system is not firing.

**[THRUSTME-NPT30]** ThrustMe, *NPT30-I2: Smart Iodine Electric Propulsion System*, product brochure, © 2021 ThrustMe.
URL: https://thrustme.fr/base/stock/ProductBannerFiles/2_thrustme-npt30-i2.pdf — open (manufacturer's brochure) — checked 2026-12-04 (fetch).
Supports: NPT30-I2-1U and -1.5U: thrust 0.3–1.1 mN; specific impulse up to 2400 s; total impulse up to 5500 N s (1U), 9500 N s (1.5U); total power 35–65 W; input 12–28 V; wet mass 1.2 kg (1U), 1.7 kg (1.5U); 96 × 96 × 113 mm (1U), 93 × 93 × 155 mm (1.5U). The brochure does not state an operating temperature range or a thrust-vector accuracy (Ch 1, 9, 12–14, 16).

**[SATSEARCH-NPT30]** satsearch, *ThrustMe NPT30-I2 1U Electric Propulsion System*, product listing.
URL: https://satsearch.co/products/thrustme-npt30-i2-1u-electric-propulsion-system — open — checked 2026-12-04 (fetch).
Supports: operating temperature −40 to +50 °C; radiation tolerance above 20 krad; I2C and CAN interfaces; repeats the brochure's thrust, impulse, power, mass and dimensions. No thrust-vector accuracy is listed (Ch 14, 16).

**[RSC-IODINE]** Royal Society of Chemistry, *Periodic Table: Iodine* (element 53).
URL: https://periodic-table.rsc.org/element/53/Iodine — open — checked 2026-12-04 (fetch).
Supports: density of solid iodine 4.933 g/cm³; melting point 113.7 °C; boiling point 184.4 °C; sublimes when heated (Ch 12, 14, App. A).

**[CGP-REVIEW]** *Controlled goods and export control screening of C2O*, `docs/compliance/CGP_EXPORT_REVIEW.md`, 4 December 2026 — internal engineering screening of this repository, not a legal determination — read 2026-12-04.
Supports: the controlled-goods reading of a liquid monopropellant module, ADN and its tank (Ch 13, §13.7). Since 2026-12-15 the volume no longer takes the status of the solid-propellant electric thrusters from this screening, which compared them with a US Munitions List threshold; their status is recorded as not confirmed.

**[EOSAT1-IODINE]** *EOSAT-1 propulsion baseline: iodine gridded-ion thruster*, `docs/compliance/EOSAT1_IODINE_BASELINE.md`, with `eosat1_iodine_sizing.py`, 4 December 2026 — internal design note — read 2026-12-04.
Supports: the iodine baseline's design values and simulator measurements quoted as [SIM] (Ch 9–16).

**[MASSE-2015]** Masse, R. K., Spores, R. A., Allen, M., Kimbrel, S. and McLean, C., "Enabling High Performance Green Propulsion for SmallSats", 29th Annual AIAA/USU Conference on Small Satellites, 2015.
URL: https://digitalcommons.usu.edu/smallsat/2015/all2015/76/ — open — checked 2026-12-01 (fetch).
Supports: AF-M315E (ASCENT) small-satellite thrusters and system design (Ch 13).

**[SPORES-2014]** Spores, R. A., Masse, R., Kimbrel, S. and McLean, C., "GPIM AF-M315E Propulsion System", AIAA/ASME/SAE/ASEE Joint Propulsion Conference, Cleveland, 28–30 July 2014.
URL: https://ntrs.nasa.gov/citations/20140012587 — open — checked 2026-12-01 (fetch).
Supports: green monopropellant feed system, catalyst preheat, qualification (Ch 13, 16).

**[FOSTER-2015]** Foster, C., Hallam, H. and Mason, J., "Orbit Determination and Differential-drag Control of Planet Labs Cubesat Constellations", arXiv:1509.03270, 2015.
URL: https://arxiv.org/abs/1509.03270 — open — checked 2026-12-01 (fetch).
Supports: GPS-less OD from ground tracking and differential-drag phasing without propulsion (Ch 7, 10).

**[MIT-16.522]** Martinez-Sanchez, M. and Lozano, P., *16.522 Space Propulsion*, MIT OpenCourseWare, Spring 2015 (CC BY-NC-SA 4.0).
URL: https://ocw.mit.edu/courses/16-522-space-propulsion-spring-2015/ — open — checked 2026-12-01 (fetch).
Supports: further reading on nozzle flow, microthrusters, electrothermal/electrostatic acceleration (Ch 12, 14). NC licence: cite and point to it; do not adapt its text or figures into this CC BY book.

**[WEBER-OM]** Weber, B., *Orbital Mechanics & Astrodynamics*, open textbook (CC BY 4.0).
URL: https://orbital-mechanics.space/ — open — checked 2026-12-01 (fetch).
Supports: CC BY companion text for two-body motion, Kepler's equation and manoeuvres; readers' refresher (Ch 2, 9).

## D. Software documentation

**[SGP4-PY]** Rhodes, B., *sgp4* Python package, version 2.27 (3 July 2026), MIT licence; wraps Vallado's C++ SGP4.
URL: https://pypi.org/project/sgp4/ — open — checked 2026-12-01 (fetch).
Supports: the propagator under `smo_common.orbit.propagator` and this volume's scripts (Ch 8; analysis/).

**[PYMSIS]** Lucas, G. et al. (SWxTREC), *pymsis* — Python interface to NRLMSIS 2.1, 2.0 and NRLMSISE-00.
URL: https://swxtrec.github.io/pymsis/ — open (MSIS2 source under NRL non-commercial terms) — checked 2026-12-01 (fetch).
Supports: density cross-checks in Ch 5 and tools/lifetime. Note the NRL licence condition in TOOLS.md.

## E. Public hardware datasheets (representative examples)

**[ECAPS-1N]** Bradford ECAPS, *1N HPGP Thruster* (product page): LMP-103S, 0.25–1 N, Isp 204–231 s (2000–2270 N s/kg), inlet 4.5–22 bar, preheat 8–10 W, 0.38 kg.
URL: https://www.ecaps.space/products-1n.php — open — checked 2026-12-01 (fetch).
Supports: real LMP-103S thruster for comparison with EOSAT-1's module (Ch 13; X4).

**[ECAPS-100mN]** Bradford ECAPS, *100mN HPGP Thruster* (product page): LMP-103S, 30–100 mN, Isp 196–209 s, inlet 2.3–4.5 bar, preheat 6.3–8 W, 0.040 kg.
URL: https://www.ecaps.space/products-100mn.php — open — checked 2026-12-01 (fetch).
Supports: as above; illustrates thrust scaling with inlet pressure (Ch 13; X4).

**[BUSEK-BGTX5]** Busek, *BGT-X5 Monoprop* (product page): ASCENT, 0.5 N, Isp 220–225 s, 565 N s, 1.5 kg BOL, 20 W, 1U.
URL: https://www.busek.com/bgtx5 — open — checked 2026-12-01 (fetch).
Supports: 1U green-monopropellant module comparable in size to EOSAT-1's (Ch 13).

**[VACCO-MIPS]** VACCO Industries, *Standard Micro-Propulsion System (MiPS)*: R134a cold gas, 10 mN, Isp 40 s, 44–250 N s, 0.3U–1U.
URL: https://cubesat-propulsion.com/standard-micro-propulsion-system/ — open — checked 2026-12-01 (fetch).
Supports: cold-gas trade option for EOSAT-1 (Ch 13).

**[ENPULSION-NANO]** ENPULSION, *NANO R3 datasheet* (DAT-00007_1.00, heritage as of March 2026): indium FEEP, 150–350 µN, Isp 2500 s at 350 µN, 5300 N s, 30–50 W, < 1.28 kg dry.
URL: https://www.enpulsion.com/wp-content/uploads/DataSheet_Nano_20260319.pdf — open — checked 2026-12-01 (fetch).
Supports: electric-propulsion trade option for EOSAT-1 (Ch 14). Added 2026-12-15 from the series research (note 07, same sheet): 12 V supply, RS-422/RS-485 data interface (Table 14.5); the January 2024 sheet (ENP2019-086 rev G.1) offered 12 V or 28 V, so the current option is to be confirmed with the maker.

---

**Units of Table 14.5 (added 2026-12-15).** Values read from the makers' public sheets for the series research (note 07 §6, December 2026) by text extraction; not re-fetched in this pass. They support only the supply, data-interface and launch-hazard columns of Table 14.5.

**[GOMSPACE-NANOPROP]** GomSpace, *NanoProp CGP3* flyer. URL: https://gomspace.com/UserFiles/Subsystems/flyer/gomspace_nanoprop_cgp3.pdf — 5 V and 12 V, under 2 W average; CAN, I2C; butane at 2 to 5 bar operating.

**[DAWN-CUBEDRIVE]** Dawn Aerospace, *CubeDrive* brochure, 4 March 2024. URL: https://dawnaerospace.com/s/DA14-CubeDrive-Brochure-20240304.pdf — 5.0 to 5.2 V digital and 12 V unregulated; CAN; nitrous oxide and propylene, self-pressurising.

**[AAC-PM200]** AAC Clyde Space (Hyperion), *PM200* datasheet, 6 August 2021. URL: https://www.aac-clyde.space/wp-content/uploads/2021/11/PM200.pdf — 5 V and 12 V, under 12 W firing; I2C or RS-422/RS-485; nitrous oxide at 45 bar nominal and propene at 9 bar. Current availability not confirmed.

**[AURORA-ARMC]** Aurora Propulsion Technologies, *Collision Avoidance Product Document*, APT-SM-DS-008 rev 1.0, 21 March 2022. URL: https://aurorapt.fi/downloads/Collision%20Avoidance%20Product%20Document.pdf — 5 W average, 12 W peak, voltage not printed; two discrete lines; water-based propellant.

**[ENPULSION-MICRO]** ENPULSION, *MICRO R3 datasheet*, DAT-00006_2.00, 2026. URL: https://www.enpulsion.com/wp-content/uploads/DataSheet_Micro_20260323.pdf — 28 V, 64 to 120 W; RS-422/RS-485; indium, unpressurised.

**[BUSEK-BIT3]** Busek, *BIT-3* datasheet v1.0, August 2021. URL: https://www.busek.com/s/BIT3_v10.pdf — 28 V, 56 to 75 W; RS-485; solid iodine, no high-pressure tank.

## Further reading (closed; no content drawn from them)

Listed by title only so the drafting pass can point to them. Not verified in this pass beyond the
editions already cited in D1/O1: Vallado, *Fundamentals of Astrodynamics and Applications* (Microcosm);
Montenbruck and Gill, *Satellite Orbits* (Springer); Tapley, Schutz and Born, *Statistical Orbit
Determination* (Elsevier); Curtis, *Orbital Mechanics for Engineering Students* (Elsevier); Sutton and
Biblarz, *Rocket Propulsion Elements* (Wiley); Wertz et al., *Space Mission Engineering: The New SMAD*.

**[EDELBAUM-1961]** Edelbaum, T. N., "Propulsion Requirements for Controllable Satellites", *ARS Journal* 31(8),
1079–1089, August 1961. DOI 10.2514/8.5723. Closed (AIAA paywall). Checked 2026-12-01 (bibliographic record at
https://www.scilit.com/publications/5547db096b4f41e182dc055a542ad926) and 2026-12-03 (review: Crossref record for the
DOI, title, author, journal, volume, issue, pages and date confirmed). Supports: attribution only of the low-thrust
circular-orbit transfer approximation in Ch 9 §9.4 and Ch 14; the formula is derived in the text from energy and
nothing else is drawn from the paper. [MIT-16.522] is the open pointer. Merged from `analysis/SOURCES_ch09.md`.

## To verify in the next pass (search budget for this session was exhausted)

These are wanted for the chapters but were not confirmed on 2026-12-01 and must not be cited until they are:
Hoots and Roehrich, *Spacetrack Report No. 3* (1980, CelesTrak PDF did not load); AFSPCMAN 91-710 Vol. 3
(CDS §2.1.3 cites it; the e-publishing PDF did not load, and its current Space Force successor must be
identified); Anflo and Crowe, AIAA 2011-5832 (PRISMA HPGP); the CanX-7 drag-sail flight paper (SmallSat or
Acta Astronautica); InflateSail flight paper; NanoSail-D2 NTRS report; UN ICG *Space Service Volume* booklet;
IS-GPS-200 current revision; IERS Conventions 2010 (TN 36); NASA LSP-REQ-317.01 dispenser/CubeSat
requirements; Foster and Estes (1992) Pc report on NTRS; Picone et al. NRLMSISE-00 (cited in D1); Orekit
documentation (site blocked the fetch tool); an open CubeSat ranging/Doppler OD paper.

Added in the editorial review of 3 December 2026 (values used in the text as labelled assumptions, not cited to a
source; to be replaced by an open reference before the final edition): the ECSS-E-ST-32 definitions of MEOP and MDP
(Ch 16 assumes MDP = MEOP at the hot-case temperature); the volumetric thermal expansion of LMP-103S (Ch 13 assumes
5 × 10⁻⁴ K⁻¹); liquid densities of R134a and butane and the specific impulse of water resistojets and butane cold
gas (Ch 12, Table 12.2), for example from the NIST Chemistry WebBook; iodine density, indium melting point and xenon
storage density (Ch 14).

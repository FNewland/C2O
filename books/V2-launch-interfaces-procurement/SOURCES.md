# V2 — Launch: Interfaces and Procurement — Sources

Every entry below was opened with WebFetch on **2026-12-01** and its title, author or issuer, date and identifier
were read from the document or its official landing page. "Supports" says what the volume will draw from it.
Format: key — citation — URL — open/closed — checked — supports.

Keys are cited in PLAN.md as `[KEY]`. Paraphrase only; at most one quote under 15 words per source; no table or
figure is reproduced from any source (spectra and limits are re-tabulated as numbers and redrawn by our scripts).

Note on method: the shared WebSearch budget for this run was exhausted before the V2 research began, so every
source was verified by fetching its URL directly (repository landing pages, standards portals, publisher PDFs),
and session listings on DigitalCommons@USU were browsed to find SmallSat Conference papers. Items that could not
be retrieved are in the "Pending verification" list at the end and **must not be cited** until checked.

## A. CubeSat and dispenser specifications

| Key | Citation | URL | Open | Checked | Supports |
|---|---|---|---|---|---|
| CDS14 | Johnstone, A. (The CubeSat Program, Cal Poly SLO), *CubeSat Design Specification (1U–12U)*, Rev. 14.1, CP-CDS-R14.1, February 2022. | https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf (mirror of https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf) | open | 2026-12-01 | Mass limits Table 1 (6U 12.00 kg), CG Table 2 (6U ±4.5/±2/±7 cm), deployment switch 2.3.2, RBF 2.3.5, three RF inhibits 2.3.7 (timer not an inhibit), deployables ≥30 min 2.4.4, RF ≥45 min 2.4.5, propulsion three inhibits 2.1.4, AFSPCMAN 91-710 Vol. 3 flow-down 2.1.2–2.1.6, battery protection 2.3.6, outgassing 2.1.7. Ch 4, 7, 10. |
| EXONOVA | Exolaunch GmbH, *EXOpod Nova User Manual — Advanced Cubesat Deployment System*, Rev. 1.2, June 2024. | https://exolaunch.com/documents/EXOpod_Nova_User_Manual_June_2024.pdf | open (free PDF) | 2026-12-01 | 6U 14.0 kg / 6UXL 16.0 kg (Table 1), rail lengths 340.5 / 365.9 mm, CG guideline ±45/±20/±70 mm (Table 2), ejection 1.2–2.4 m/s band (Fig. 15), tip-off < 10 deg/s and ±7.5° half-cone (2.5), deployer telemetry switches, RBF set, access windows, integration and transport (Sec. 7). Ch 4, 5, 12, 13. |
| EXOPAGE | Exolaunch, "EXOpod" product page (EXOpod Nova; mass up to 30 % above CDS limits). | https://exolaunch.com/exopod.html | open | 2026-12-01 | Context for dispenser-specific mass allowances. Ch 4. |
| QUADPACK | ISISPACE, "QuadPack CubeSat deployer" product page (12U European launch adapter). | https://www.isispace.nl/product/quadpack-cubesat-deployer/ | open | 2026-12-01 | Existence and class of the QuadPack deployer (no numbers drawn). Ch 4. |
| JSSOD | JAXA Human Spaceflight Technology Directorate, "JEM Small Satellite Orbital Deployer (J-SSOD)" web page. | https://humans-in-space.jaxa.jp/en/biz-lab/experiment/facility/ef/jssod/ | open | 2026-12-01 | 1U–6U and W6U sizes, 380–420 km × 51.6° release orbit (the mass limits are taken from JSSOD-ICD since 2026-12-15; the 6.8 kg W6U figure formerly attributed to this page is in no revision of the ICD that could be read), commercial service providers selected 2018. Ch 1, 4. |
| HEVNER11 | Hevner, R., Holemans, W., Puig-Suari, J., Twiggs, R., "An Advanced Standard for CubeSats", 25th AIAA/USU Conference on Small Satellites, Logan UT, 2011 (slides SSC11-II-3). | https://digitalcommons.usu.edu/smallsat/2011/all2011/15/ | open | 2026-12-01 | Origin of the 6U/12U/27U standard and the canisterized (CSD-type) dispenser concept; 6U at 12 kg. Ch 4. |

## B. Launch vehicle and rideshare user guides

| Key | Citation | URL | Open | Checked | Supports |
|---|---|---|---|---|---|
| SXRPUG | Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026. | https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf | open | 2026-12-01 | CubeSat-dispenser QSL (10 g axial, 17 g lateral, Table 4-1), random MPE breakpoints and 5.57 grms (Table 4-6), shock (Table 4-5), transmitter turn-on delay table (4-10), separation 0.3–1.0 m/s and containerized exceptions, 120 s appendage / 7-day propulsion rules, 18 SDS registration by L-2 months, pressure-vessel factors (Table 5-6) and thresholds 20 000 J / 100 psid (Table 5-7), propellant-release inhibits (5.5.7), inhibit verification during random vibration (6.7.7), L-8 month milestones (Fig. 1-2). Ch 2, 3, 7, 9, 10, 12, 13. |
| SXFUG | Space Exploration Technologies Corp., *Falcon User's Guide*, Version 8, March 2025 (file dated 2025-05-09). | https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf | open | 2026-12-01 | Structure of a dedicated-launch user guide (environments Sec. 5, PAF, mission integration); pointer to the rideshare guide. Ch 2. |
| VEGACUM | Arianespace, *Vega C User's Manual*, Issue 0 Revision 0, May 2018. | https://www.arianespace.com/wp-content/uploads/2018/07/Vega-C-user-manual-Issue-0-Revision-0_20180705.pdf | open | 2026-12-01 | European user-manual structure; SSMS and VAMPIRE rideshare configurations; mechanical environment sections 3.2.1–3.2.8; DCI (ICD) and DUA (application to use) vocabulary; campaign phase durations (Table 3.4.2.2.a). Ch 2, 5, 12. |
| SOA26 | Weston, S. (ed.), *State-of-the-Art Small Spacecraft Technology*, NASA/TP-20260003140, NASA Ames Research Center Small Spacecraft Systems Virtual Institute, May 2026. Chapter 10 "Integration, Launch, Deployment, and Orbital Transport". | https://www.nasa.gov/wp-content/uploads/2026/05/soa-2026.pdf | open | 2026-12-01 | Launch brokers and integrators (10.2.1), dedicated vs rideshare paradigms (10.3), dedicated small launchers (Table 10-1), dispenser catalogue (Table 10-2: CSD, NRCSD, EXOpod Nova, QuadPack, J-SSOD and others), OTVs (10.5), ISS deployment 400–420 km (10.6.1), Transporter price point (from about $350k for about 50 kg). Ch 1, 4, 6. |

## C. Programmes and procurement

| Key | Citation | URL | Open | Checked | Supports |
|---|---|---|---|---|---|
| CS101 | NASA CubeSat Launch Initiative (prepared by Cal Poly CubeSat Systems Engineer Lab), *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017. | https://www.nasa.gov/wp-content/uploads/2017/03/nasa_csli_cubesat_101_508.pdf | open | 2026-12-01 | CSLI cycle (AoPO, selection, manifest, ELaNa), mission integrator and MRR, DITL testing of inhibits and timers, delivery 4 weeks–6 months before launch, licensing timelines (FCC/NTIA, NOAA), flight certification document set, post-launch identification from launch-provider state vectors and TLEs. Ch 6, 11, 12, 13, 14. |
| CSLI | NASA Kennedy Space Center, "CubeSat Launch Initiative" web page. | https://www.nasa.gov/kennedy/launch-services-program/cubesat-launch-initiative/ | open | 2026-12-01 | Programme scope (over 150 CubeSats launched), eligibility, ELaNa numbering. Ch 6. |
| SKROBOT11 | Skrobot, G. (NASA LSP), "ELaNa – Educational Launch of Nanosatellite Enhance Education through Space Flight", 25th AIAA/USU Conference on Small Satellites, 2011 (SSC11-II-2). | https://digitalcommons.usu.edu/smallsat/2011/all2011/14/ | open | 2026-12-01 | NASA reviews and processes for CubeSats on ELVs; ELaNa I loss as a programme-risk example. Ch 6. |
| FYS26 | ESA Education, "Fly Your Satellite! teams gather in Munich", 30 April 2026. | https://education.esa.int/fly_your_satellite_teams_gather_in_munich/ | open | 2026-12-01 | Existence of ESA Fly Your Satellite! cycles 3–4, EIRSAT-1 flown under FYS 2, mentoring model. Ch 6. |
| CSACCP | Canadian Space Agency, "Canadian CubeSat Project" web page (published 2017-04-12, modified 2024-04-25). | https://www.asc-csa.gc.ca/eng/satellites/cubesat/ | open | 2026-12-01 | Canadian university launch-access programme as an example (no launch details drawn). Ch 6. |
| ANDREWS11 | Andrews, J. (Spaceflight Services) and Bonnema, A. (ISL), "Ticket To Space — How to Get your Small Satellite from the Cleanroom to Orbit", 25th AIAA/USU Conference on Small Satellites, 2011. | https://digitalcommons.usu.edu/smallsat/2011/all2011/20/ | open | 2026-12-01 | The launch-broker model and lead times. Ch 6. |
| PUIG11 | Puig-Suari, J., Coelho, R. (Cal Poly), Williams, S., Aguero, V., Leveque, K., Klofas, B. (SRI), "Recent CubeSat Launch Experiences on U.S. Launch Vehicles", 25th AIAA/USU Conference on Small Satellites, 2011 (SSC11-II-6). | https://digitalcommons.usu.edu/smallsat/2011/all2011/18/ | open | 2026-12-01 | Secondary-payload model, dependence on the primary's schedule. Ch 1, 6. |
| HADALLER16 | Hadaller, A., Seah, C., Andrews, J., Blake, C., Wegner, P. (Spaceflight Industries), "Spaceflight's FORMOSAT-5/SHERPA Mission: How to Set a World Record for the Number of Satellites Deployed in a Single Launch", 30th AIAA/USU Conference on Small Satellites, 2016. | https://digitalcommons.usu.edu/smallsat/2016/TS2Launch/5/ | open | 2026-12-01 | Multi-payload rideshare integration, deployment sequencing, no-harm procedures. Ch 1, 4, 12. |
| BRAUN16 | Braun, B., Sims, S. M. (Aerospace Corp.), Reese, K., Butzin, D. (USAF SMC), Voss, D. (AFRL), "Navigating the Policy Compliance Roadmap for Small Satellites", 30th AIAA/USU Conference on Small Satellites, 2016. | https://digitalcommons.usu.edu/smallsat/2016/TS2Launch/6/ | open | 2026-12-01 | Policy and approval roadmap for rideshare payloads: imaging, frequency coordination, debris mitigation. Ch 6, 14. |
| HERSHEY16 | Hershey, M. P., Newswander, D. R., Evernden, B. A. (NASA JSC), "Solidifying Small Satellite Access to Orbit via the International Space Station (ISS): Cyclops' Deployment of the Lonestar SmallSat from the ISS", 30th AIAA/USU Conference on Small Satellites, 2016. | https://digitalcommons.usu.edu/smallsat/2016/TS2Launch/4/ | open | 2026-12-01 | ISS deployment ConOps, interfaces and process for 10–100 kg spacecraft. Ch 1, 4. |
| RANKIN19 | Rankin, K., McNeil, I., Rankin, I., Stochaj, S. (NMSU), "How Not to Build a CubeSat — Lessons Learned from Developing and Launching NMSU's First CubeSat", 33rd AIAA/USU Conference on Small Satellites, 2019. | https://digitalcommons.usu.edu/smallsat/2019/all2019/54 | open | 2026-12-01 | University team path through ELaNa 20, schedule realism (six years to launch). Ch 6, 12. |
| NEWMAN22 | Newman, L., "Safe Space Conduct: NASA Best Practices for SmallSats", 36th Annual Small Satellite Conference, 2022 (Weekday Session 4: Future Directions; published 9 August 2022). | https://digitalcommons.usu.edu/smallsat/2022/all2022/160 | open (PDF) | 2026-12-01; reviewer re-check 2026-12-03 (title, author, year, session confirmed) | Further reading only (Ch 13 reference list); no content is drawn from it, because the PDF was not read. |

## D. Launch safety, pressure systems, structures and verification standards

| Key | Citation | URL | Open | Checked | Supports |
|---|---|---|---|---|---|
| NSTD871924 | NASA, *NASA Payload Safety Requirements*, NASA-STD-8719.24 Rev. A, 30 March 2022 (base volume and annex requirements table). | https://standards.nasa.gov/standard/NASA/NASA-STD-871924 | open | 2026-12-01 | Payload safety process on expendable launchers, adapted from the US Air Force range requirements; hazard categories for batteries, pressure systems, propellants, RF, deployables; safety data package. Ch 7, 8, 9, 10. |
| NSTD5001 | NASA, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA-STD-5001B with Change 3, 6 August 2014 (change 24 October 2022). | https://standards.nasa.gov/standard/NASA/NASA-STD-5001 | open | 2026-12-01 | Factors of safety and test factors for structures and pressurised hardware, NASA side. Ch 3, 9. |
| GEVS | NASA GSFC, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021. | https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000 | open | 2026-12-01 | Workmanship random-vibration level (6.8 grms), protoflight/qualification test philosophy. Ch 3, 11. |
| NSTD871914 | NASA, *Process for Limiting Orbital Debris*, NASA-STD-8719.14 Rev. C, 5 November 2021. | https://standards.nasa.gov/standard/NASA/NASA-STD-871914 | open | 2026-12-01 | Orbital debris assessment that launch providers request with the payload deliverables; interface to L2. Ch 7, 14. |
| NASASEH | Hirshorn, S. R., Voss, L. D., Bromley, L. K., *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, NASA, 2017. | https://ntrs.nasa.gov/citations/20170001761 | open | 2026-12-01 | Interface management, ICD life cycle, FRR/LRR and transition process (NASA equivalents of ECSS terms). Ch 5, 11. |
| E102403 | ECSS, *Space engineering — Interface management*, ECSS-E-ST-10-24C Rev.1, 15 November 2024. | https://ecss.nl/standard/ecss-e-st-10-24c-rev-1-interface-management-15-november-2024/ | open (free registration) | 2026-12-01 | IRD/ICD/IDD/IID DRDs (Annexes A–D), interface process; launcher interface handled through the launcher user manual. Ch 5. |
| E1003 | ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. | https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/ | open (free registration) | 2026-12-01 | Qualification, protoflight and acceptance test levels and margins (ECSS side). Ch 3, 11. |
| E1002 | ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. | https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/ | open (free registration) | 2026-12-01 | Verification methods, verification control document, close-out before launch. Ch 11. |
| Q40 | ECSS, *Space product assurance — Safety*, ECSS-Q-ST-40C Rev.1, 15 February 2017. | https://ecss.nl/standard/ecss-q-st-40c-rev-1-safety-15-february-2017/ | open (free registration) | 2026-12-01 | Hazard analysis, safety risk, hazard control and verification (ECSS side of the safety data package). Ch 7. |
| E3202 | ECSS, *Space engineering — Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025 (supersedes Rev.1 of 15 November 2008). | https://ecss.nl/standard/ecss-e-st-32-02c-rev-1-structural-design-and-verification-of-pressurized-hardware/ | open (free registration) | 2026-12-01; reviewer re-check 2026-12-03 | Verified 2026-12-03 on the Rev.1 page: "cancelled and superseded by" Rev.2, 15 October 2025; scope covers pressure vessels, pressurised structures and pressure components (valves, pumps, lines, fittings, hoses). The Rev.2 page itself was not opened (only a preview link exists). Ch 9 now cites the scope only; an earlier claim about leak-before-burst and safe-life content was removed because the scope text does not show it. |

## E. Orbit data, tracking and first contact

| Key | Citation | URL | Open | Checked | Supports |
|---|---|---|---|---|---|
| CCSDS502 | CCSDS, *Orbit Data Messages*, Recommended Standard CCSDS 502.0-B-3 (Blue Book, Issue 3), April 2023 (EC 1, May 2023). | https://ccsds.org/Pubs/502x0b3e1.pdf | open | 2026-12-01 | OPM/OMM/OEM/OCM as the format of the launcher's separation state vector and of operator ephemerides. Ch 13. |
| SDSHB | 18th and 19th Space Defense Squadrons, *Spaceflight Safety Handbook for Satellite Operators*, Version 1.7, April 2023. | https://www.space-track.org/documents/SFS_Handbook_For_Operators_V1.7.pdf | open | 2026-12-01 | Satellite registration before launch, launch and early-orbit screening, catalogue numbers (5- and 9-digit), ephemeris formats incl. OEM in MEME J2000. Ch 13, 14. |
| OMALIA19 | O'Malia, K., Stuart, G., Fackrell, K., Powner, H., Leisman, G. (Millennium Engineering and Integration), Wallner, M. (Rincon Research), Minelli, G. (NPS), "Needle in a Haystack: Finding Two S-band CubeSats in a Swarm of 64 Within 24 Hours", 33rd AIAA/USU Conference on Small Satellites, 2019. | https://digitalcommons.usu.edu/smallsat/2019/all2019/115 | open | 2026-12-01 | SSO-A: 11 days to catalogue 64 objects; acquisition strategies for S-band contact within 24 h. Ch 13. |
| OPSSAT19 | ESA, "OPS-SAT in orbit: a stepping stone to smarter space operations", 20 December 2019. | https://www.esa.int/Enabling_Support/Operations/OPS-SAT_in_orbit_a_stepping_stone_to_smarter_space_operations | open | 2026-12-01 | First signal about 24 min after separation, received by a radio amateur. Ch 13. |
| MCDONALD22 | McDonald, D. (Georgia Tech), "Recovery of a Lost Satellite: The ARMADILLO Mission", 36th Annual Small Satellite Conference, 2022. | https://digitalcommons.usu.edu/smallsat/2022/all2022/4 | open | 2026-12-01 | Reset-condition design flaw found only in orbit; late recovery after 949 days (lesson for inhibit and timer logic). Ch 10, 13. |

## F. Licensing, registration, liability and insurance (interface to L1)

| Key | Citation | URL | Open | Checked | Supports |
|---|---|---|---|---|---|
| OST | UNOOSA, "Treaty on Principles Governing the Activities of States in the Exploration and Use of Outer Space, including the Moon and Other Celestial Bodies" (introduction page). | https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/introouterspacetreaty.html | open | 2026-12-01 | State responsibility and liability as the root of national licensing. Ch 14. |
| LIAB | UNOOSA, *Convention on International Liability for Damage Caused by Space Objects*, GA resolution 2777 (XXVI), adopted 29 November 1971. | https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/liability-convention.html | open | 2026-12-01 | Absolute liability on the surface (Art. II) vs fault-based in space (Art. III); the basis of third-party liability insurance. Ch 14. |
| REGCONV | UNOOSA, *Convention on Registration of Objects Launched into Outer Space*, GA resolution 3235 (XXIX), 12 November 1974. | https://www.unoosa.org/oosa/en/ourwork/spacelaw/treaties/registration-convention.html | open | 2026-12-01 | Article IV registration data (launching State, designator, date/location, nodal period, inclination, apogee, perigee, function). Ch 14. |
| ITURR | ITU, *Radio Regulations*, edition of 2024 (PDF free for personal use). | https://www.itu.int/pub/R-REG-RR | open | 2026-12-01 | Frequency assignment and notification behind the launch-provider's request for spectrum authorisation. Ch 14. |
| ISEDN2 | Innovation, Science and Economic Development Canada, "N2 — Space Station Licences" (standard conditions of licence), issued 2021-04-14, modified 2026-04-24. | https://ised-isde.canada.ca/site/spectrum-management-telecommunications/en/node/1372 | open | 2026-12-01 | Canadian space station licence conditions incl. pre-launch licensing, debris mitigation, SSA. Ch 14. |
| RSSSA | Government of Canada, *Remote Sensing Space Systems Act*, S.C. 2005, c. 45. | https://laws-lois.justice.gc.ca/eng/acts/r-5.4/ | open | 2026-12-01 | Licence requirement for a Canadian-operated EO spacecraft (EOSAT-1 imager). Ch 14. |
| RSSSR | Government of Canada, *Remote Sensing Space Systems Regulations*, SOR/2007-66, registered 29 March 2007. | https://laws.justice.gc.ca/eng/regulations/SOR-2007-66/FullText.html | open | 2026-12-01 | Application content (Schedule 1: launch details, orbit, disposal, command and data protection plans). Ch 14. |
| FCC2274 | FCC, *Space Innovation; Mitigation of Orbital Debris in the New Space Age*, Second Report and Order, FCC 22-74, IB Dockets 22-271 and 18-313, adopted 29 September 2022. | https://docs.fcc.gov/public/attachments/FCC-22-74A1_Rcd.pdf | open | 2026-12-01 | Five-year post-mission disposal rule as a launch-licensing condition for US-licensed spacecraft; EOSAT-1's disposal design. Ch 14. |
| UKSIA | UK Parliament, *Space Industry Act 2018*, 2018 c. 5, sections 34–38 (liability, indemnity, insurance). | https://www.legislation.gov.uk/ukpga/2018/5/contents | open | 2026-12-01 | Example of a national regime that makes third-party liability insurance a licence condition. Ch 14. |
| UKSIR | UK, *The Space Industry Regulations 2021*, SI 2021 No. 792, Part 13 "Liabilities and indemnities" (regs 218–221). | https://www.legislation.gov.uk/uksi/2021/792/contents | open | 2026-12-01 | Liability limit and indemnity mechanics in a licence regime. Ch 14. |

## G. Propulsion and teaching material

| Key | Citation | URL | Open | Checked | Supports |
|---|---|---|---|---|---|
| MASSE15 | Masse, R. K., Spores, R. A., Allen, M., Kimbrel, S. (Aerojet Rocketdyne), McLean, C. (Ball Aerospace), "Enabling High Performance Green Propulsion for SmallSats", 29th AIAA/USU Conference on Small Satellites, 2015. | https://digitalcommons.usu.edu/smallsat/2015/all2015/76/ | open | 2026-12-01 | Green monopropellant (AF-M315E class) for small satellites; why "green" propellants lighten launch-site handling relative to hydrazine. Ch 9. (Page abstract text mismatched; read the PDF before use.) **Not cited in the chapters as written**; kept for the author, not counted below. |
| MITOCW16851 | Miller, D., Keesee, J., *16.851 Satellite Engineering*, MIT OpenCourseWare, Fall 2003, lecture 1 "Launch Systems". Licence CC BY-NC-SA 4.0. | https://ocw.mit.edu/courses/16-851-satellite-engineering-fall-2003/pages/lecture-notes/ | open (NC licence: further reading only, no content adapted into CC BY text) | 2026-12-01 | Further reading on launch-vehicle performance. Ch 2. |

## H. Series sources (internal, cited by volume number)

- D1, *Concurrent Spacecraft Design*, ch. 12 (CDS compliance, launch loads, GEVS workmanship table) and ch. 16 (launch as a WBS cost element, reviews).
- O1, *Spacecraft Mission Operations*, ch. 12 (FRR/LRR from the operations side), ch. 14 (separation to first contact; the 31-minute beacon deviation), and `NUMBER_LOG.md`.

Count of verified external references cited in the chapters: **49** (A 6, B 4, C 12, D 10, E 5, F 10, G 1 [MITOCW16851, further reading], I 1 [CFR173185]). MASSE15 is listed but not cited.

## Pending verification — do not cite until checked

These are needed by the plan but could not be opened on 2026-12-01 (site error, robots block or URL unknown, and no
search budget left). Each must be found and confirmed before drafting the chapter that needs it.

| Wanted item | Why | Status |
|---|---|---|
| NASA LSP, *Program Level Dispenser and CubeSat Requirements Document*, LSP-REQ-317.01 | NASA-procured CubeSat launch requirements (named by CS101) | Number confirmed via CS101; document not retrieved |
| US Air Force Space Command Manual 91-710 Vol. 3 (range safety user requirements: pressure, propellant, batteries) | CDS 2.1.2–2.1.6 flows it down | Named by CDS14; PDF fetch failed |
| UN, *Manual of Tests and Criteria*, Section 38.3 (lithium batteries, transport) | Shipping batteries to the launch site | UNECE pages failed |
| ECSS-E-ST-32-02C Rev.2 page; ECSS-E-ST-35C Rev.1; ECSS-E-ST-32-10C Rev.2; ECSS-M-ST-10-01C; ECSS-E-ST-20C Rev.2; ECSS-E-ST-70C | Pressurised hardware, propulsion, factors of safety, reviews, batteries, operations | ecss.nl redirected to an outage page during checking; recheck |
| NASA VADR (Venture-class Acquisition of Dedicated and Rideshare) contract page | procurement example | fetch failed |
| UK Space Agency/CAA orbital liabilities and insurance consultation | insurance amounts | fetch failed |
| Lithium-ion battery safety guidance on NTRS (NESC) | battery hazards | URL unknown |
| Open source for space insurance market structure (pre-launch, launch, in-orbit, TPL) | Ch 14 insurance basics | none found yet; Ch 14 rests on LIAB, UKSIA, UKSIR until one is |

## I. Sources added during drafting (merged from `analysis/SOURCES_ch08.md` and `analysis/SOURCES_ch14.md`, 2026-12-03)

| Key | Citation | URL | Open | Checked | Supports |
|---|---|---|---|---|---|
| CFR173185 | United States, *Code of Federal Regulations*, Title 49, Subtitle B, Chapter I, Subchapter C, Part 173, Subpart E, §173.185 "Lithium cells and batteries" (PHMSA), eCFR current text (authoritative but unofficial eCFR rendering). | https://www.ecfr.gov/current/title-49/subtitle-B/chapter-I/subchapter-C/part-173/subpart-E/section-173.185 | open | 2026-12-01 (WebFetch) | (a)(1) cell/battery type must meet UN Manual of Tests and Criteria Part III §38.3 (Rev. 3 Amd 1 or later); (a)(2)–(a)(3) test record and test summary contents; (a)(4) venting/short/reverse-current design; (b) packaging; (c) exceptions for ≤ 20 Wh cells and ≤ 100 Wh batteries; (e) low-production and prototype batteries. Ch 8 §8.3, §8.5. |

Notes from the same pass (no new key; recorded for the editor):
- [SXRPUG] v11 content read on 2026-12-01 and used in Chapters 5–8: §5.5.4 (batteries as other pressurized equipment),
  §5.5.7, §6.7.7, §7.6, §9.4–9.6, §9.5.7, §11.1–11.3, App. D/I battery readiness scenarios, App. E (OPM), App. F
  (licensing certification), Table G-3 (customer deliverables and L-x dates). The guide does not state payment, insurance
  amounts or UN 38.3; those remain assumptions or pending.
- [CDS14] Rev 14.1 read on 2026-12-01: the waiver section and waiver form were removed in Rev 14 (no DAR process in the
  document); §2.1.5 is a Note quoting the 100 Wh airline rule.
- [E102403] ecss.nl page read on 2026-12-01: Annex D is the Interface Identification Document; Annex C IDD is also called
  single-end ICD; launch segment covered only for ICD aspects under the launcher user manual.
- UN *Manual of Tests and Criteria* §38.3 itself: still pending (UNECE pages returned client errors); not cited directly.

### Clause notes from Chapter 14 (no new keys)

No new reference was added. Two existing entries were re-read clause by clause with WebFetch on 2026-12-01; the editor may extend their "Supports" column in SOURCES.md:

| Key | Clauses read and used | Supports (addition) |
|---|---|---|
| ISEDN2 | Conditions 3, 6, 8–11, 15, 16, 18, 19.2, 19.3 | Modification from pre-operational to operational at least 60 d before launch (cl. 9); LEO NGSO re-entry no later than 5 years after end of life with ≥ 90 % success (cl. 15); SSA service registration and ephemeris sharing (cl. 16); earth station licensing (cl. 18); coordination and notification expected before launch (cl. 19.2); 6 months' notice before de-orbit (cl. 19.3). Ch 12, 14, App B. |
| RSSSR | ss. 5(2), 7, 20, 21, 22, 23; Schedule 1 items 9–30 | 180-day (90-day) response period (s. 7); PDR/CDR reports within 45 d (s. 20(3)); launch report ≥ 45 d before launch (s. 22(1)); report within 21 d of becoming operational (s. 23(1)); Schedule 1 launch, orbit, disposal, propulsion reserve and command/data protection items. Ch 12, 14, App B. |

Chapter 12 also cites [CFR173185], added by Chapter 8 in `SOURCES_ch08.md`, for the dangerous-goods treatment of equipment containing lithium-ion batteries.

## J. Reviewer's source check, 2026-12-03

- Every bracketed key cited in `chapters/*.md` was matched against this file by script: 49 keys cited, all present; no citation of an item on the pending list (SSCMAN/AFSPCMAN 91-710, the UN Manual and NRCSD appear only as named by SXRPUG, CDS14, CFR173185 or SOA26, never as sources in their own right).
- Re-verified by WebFetch on 2026-12-03: E3202 (supersession and scope; text narrowed), NEWMAN22 (bibliographic data). Attempts to re-open CFR173185 (eCFR) and SXRPUG (PDF) were blocked in the reviewer's session (permission not granted); both rest on the drafters' WebFetch of 2026-12-01 and should be re-opened by the author before publication.
- No citation was removed for lack of verification; one unsupported content claim attributed to E3202 was removed from Chapter 9.

## Added 2026-12-15 (GenCube review)

Reading status: "direct" means the PDF was read for research file 14; "extracted" means read by text extraction for
research files 03, 04 and 11 and still to be checked against the document. Chapters cite the extracted ones with
"as read for this edition" or a to-be-confirmed marker. Four items left the pending list above: JSC 20793, the
Nanoracks interface definition document, the CSD payload specification and the CDS Appendix B drawing check.

| Key | Citation | URL | Open | Status | Supports |
|---|---|---|---|---|---|
| JSSOD-ICD | JAXA, *JEM Payload Accommodation Handbook, Vol. 8, Small Satellite Deployment Interface Control Document*, JX-ESPC-101133-E, Revision E, April 2023 (with E-1 change pages). | https://humans-in-space.jaxa.jp/kibouser/library/item/jx-espc_8e_en.pdf | open | direct for clauses 2.1.2 and 2.1.5; extracted elsewhere | W6U 10.2 kg (340.5 mm) and 10.8 kg (366.0 mm); 0.13 to 1.33 kg per U; ballistic number 115 kg/m². Ch 1, 4, Appendix D. |
| CDS14 (Appendix B) | Same document as CDS14: drawings CDS-14-004 (3U, 340.5 mm), CDS-14-007 (6U, 366.0 mm), CDS-14-008 (12U, 366.0 mm). | as CDS14 | open | direct (rendered pages) | 6U and 12U rail length. Ch 4. |
| CDS6U | The CubeSat Program, Cal Poly SLO, *6U CubeSat Design Specification*, Rev. 1.0, CP-6UCDS-1.0, 7 June 2018. | https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf | open | extracted for clause 3.1.5 | Stored chemical energy no more than 100 Wh. Ch 7, 8, V2-DR-21. |
| CSDSPEC | Planetary Systems Corporation (Rocket Lab), *Payload Specification for 3U, 6U and 12U*, 2002367 Rev. F, 2018. | https://www.rocketlabusa.com/assets/Uploads/PSC/Rocket%20Lab%20PSC%20-%202002367F%20Payload%20Spec%20for%203U%206U%2012U.pdf | open | direct for the tab length row; other tables not used | Tab length 361 to 366 mm. Ch 4 §4.3. |
| NRCSD-IDD | Nanoracks, *NanoRacks CubeSat Deployer (NRCSD) Interface Definition Document*, NR-NRCSD-S0003, 29 May 2018. A later reissue was not found. | https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Nanoracks-CubeSat-Deployer-NRCSD-IDD.pdf | open | extracted | Mass limits, rail edge radius, three switches with a ground-leg inhibit (4.1.4), test levels, schedule. Ch 4 Table 4.4, Ch 10. |
| NRDD-IDD | Nanoracks, *NanoRacks DoubleWide Deployer (NRDD) Interface Definition Document*, NR-NRCSD-S0002 Rev. A, 20 September 2017. | https://nanoracks.com/wp-content/uploads/Nanoracks-DoubleWide-Deployer-NRCSD-IDD.pdf | open | extracted through a stored copy; not opened first-hand | 6U 12.0 kg; rail 366 mm +0/−65. Ch 4 Table 4.4. |
| JSC20793 | NASA Johnson Space Center, *Crewed Space Vehicle Battery Safety Requirements*, JSC 20793 Rev. D, March 2017. | https://ntrs.nasa.gov/api/citations/20170009182/downloads/20170009182.pdf | open | extracted | Battery acceptance on the ISS route; 80 Wh trigger. Ch 4 §4.4.1. |
| EU2021-821 | Regulation (EU) 2021/821, Annex I as amended (consolidated copy of November 2025 on a university site; European Commission dual-use export page). | https://policy.trade.ec.europa.eu/help-exporters-and-importers/exporting-dual-use-items_en | open | extracted from a third-party copy; later amendments unread | Annex I entries named in Ch 6 §6.6.4. |
| CSS-TERMS | ISIS – Innovative Solutions In Space B.V., general terms and conditions (CubeSatShop; ISISPACE). | https://www.cubesatshop.com/general-terms-and-conditions/ ; https://isispace.nl/terms-and-conditions/ | open | extracted | End User Statement, Mission Statement, licence refusal as force majeure. Ch 6 §6.6.4. |
| CSS-CAT | CubeSatShop product pages (structures, electric thruster). | https://www.cubesatshop.com/ | open | stored copies of unknown date; indicative only | Lead times 4 to 6 and 16 weeks. Ch 6 §6.6.4. |

Clause readings added to SXRPUG: section 6.1 (test approach) and Table G-3 (environmental verification report at
L-2 months), both extracted and marked to be confirmed in Chapter 3 and Appendix B.

# S1 — Sources

Verified references for *Spacecraft Structures: Design, Analysis and Test*. Every entry was looked up on 2026-12-01 by
web search and/or by fetching the document or its landing page; title, author or issuing body, date and identifier were
confirmed against that page or the document's title page. "Open" means free to read (ECSS documents are free after
registration at ecss.nl and are cited as open, per the drafting brief). Keys are used in `PLAN.md`.

Notes on what was checked inside the documents (not only their existence) are given in *Supports*. Where a value is
quoted in `NUMBERS.md` or `PLAN.md`, the table or clause it was read from is named.

## A. ECSS standards and handbooks

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ECSS-E-ST-32 | ECSS, *Space engineering — Structural general requirements*, ECSS-E-ST-32C Rev.1, ECSS Secretariat, ESA-ESTEC, 15 November 2008. | https://ecss.nl/standard/ecss-e-st-32c-rev-1-structural-general-requirements/ | Open | 2026-12-01 | Structural requirements and verification process across the life cycle (Ch. 1, 4, 13, 14). |
| ECSS-E-ST-32-10 | ECSS, *Space engineering — Structural factors of safety for spaceflight hardware*, ECSS-E-ST-32-10C Rev.2 Corr.1, 1 August 2019. | https://ecss.nl/wp-content/uploads/2019/09/ECSS-E-ST-32-10C_Rev.2-Corr.1(1August2019).pdf | Open | 2026-12-01 | Read: Fig. 4-1 logic; Table 4-1 (satellite Coef A = KQ·KP·KM, B = FOSY·KLD, C = FOSU·KLD); Table 4-2 (KQ 1.25, KA 1.0); Table 4-3 (metallic FOSY 1.1/FOSU 1.25 test-verified, 1.25/2.0 analysis-only); Table 4-4 joints; Table 4-5 buckling; clause 4.1.4.2 (KM ≈ 1.2 early); clause 4.2.1d (KQ at system level only). NUMBERS H6. Ch. 4. |
| ECSS-E-ST-32-01 | ECSS, *Space engineering — Fracture control*, ECSS-E-ST-32-01C Rev.2, 30 July 2021. | https://ecss.nl/standards/active-standards/engineering/ | Open | 2026-12-01 | Fracture-control classification of parts, pressurised items (Ch. 3, 12). |
| ECSS-E-ST-32-02 | ECSS, *Space engineering — Structural design and verification of pressurized hardware*, ECSS-E-ST-32-02C Rev.2, 15 October 2025. | https://ecss.nl/standard/ecss-e-st-32-02c-rev-2-structural-design-and-verification-of-pressurized-hardware-15-november-2008/ | Open | 2026-12-01 | Proof and burst factors and verification of the 22 bar propellant tank (Ch. 12). Table values to be read when Ch. 12 is drafted. |
| ECSS-E-ST-32-03 | ECSS, *Space engineering — Structural finite element models*, ECSS-E-ST-32-03C, 31 July 2008. | https://ecss.nl/wp-content/uploads/standards/ecss-e/ECSS-E-ST-32-03C31July2008.pdf | Open | 2026-12-01 | Read: clause 5 model checks (geometry, topology, rigid-body mass matrix, rigid-body strain energy ≤ 1E-3 J and residual forces ≤ 0.1 N typical, unit-load check, residual work ratio ~1E-8, isothermal stress-free check). Ch. 10; TOOLS fe-route checks. |
| ECSS-E-ST-32-08 | ECSS, *Space engineering — Materials*, ECSS-E-ST-32-08C Rev.1, 15 October 2014. | https://ecss.nl/wp-content/uploads/2014/10/ECSS-E-ST-32-08C-Rev.1(15October2014).pdf | Open | 2026-12-01 | Material selection, allowables and characterisation requirements (Ch. 3). |
| ECSS-E-ST-32-11 | ECSS, *Space engineering — Modal survey assessment*, ECSS-E-ST-32-11C, 31 July 2008. | https://ecss.nl/wp-content/uploads/standards/ecss-e/ECSS-E-ST-32-11C31July2008.pdf | Open | 2026-12-01 | Read: Table 5-3 test–analysis correlation criteria (fundamental modes MAC > 0.9, Δf < 3 %; modes > 10 % effective mass MAC > 0.85, Δf < 5 %; others MAC > 0.8, Δf < 10 %; cross-orthogonality 0.9/0.1); Table 5-4 reduced-model criteria; effective-mass definitions. Ch. 8, 14; TOOLS correlation. |
| ECSS-E-ST-33-01 | ECSS, *Space engineering — Mechanisms*, ECSS-E-ST-33-01C Rev.2, 1 March 2019. | https://ecss.nl/wp-content/uploads/2019/05/ECSS-E-ST-33-01C-Rev.2(1March2019).pdf | Open | 2026-12-01 | Read: clause 4.7.5.3 motorisation; Table 4-2 uncertainty factors (inertia 1.1, spring 1.2, magnetic 1.5, friction/hysteresis/harness 3, adhesion 3; measured values lower); T_min = 2 × (factored resistive sum) + 1.25 T_D + T_L. Ch. 11. |
| ECSS-E-ST-10-02 | ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. | https://ecss.nl/standards/active-standards/engineering/ | Open | 2026-12-01 | Verification methods and planning (Ch. 1, 13). |
| ECSS-E-ST-10-03 | ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. | https://ecss.nl/wp-content/uploads/2022/05/ECSS-E-ST-10-03-Rev.1(31May2022).pdf | Open | 2026-12-01 | Read: Table 6-6 space-segment-element protoflight levels (static/sine burst KQ × limit; random MPE + 3 dB, 1 min/axis; sine KQ × limit, 4 oct/min, 5–100 Hz; shock by device actuation without margin); test tolerances; Tables 5-2/5-4/5-6 equipment levels. Ch. 13. |
| ECSS-E-HB-10-03 | ECSS, *Space engineering — Testing guidelines*, ECSS-E-HB-10-03A, 31 May 2022. | https://ecss.nl/home/ecss-e-hb-10-03a-testing-guidelines-31-may-2022/ | Open | 2026-12-01 | Rationale for test levels and sequences (Ch. 13). |
| ECSS-E-HB-32-20 | ECSS, *Space engineering — Structural materials handbook*, ECSS-E-HB-32-20 Parts 1A–8A (Part 1: overview and material properties and applications; Part 3: load transfer and design of joints and design of structures), 20 March 2011. | https://ecss.nl/wp-content/uploads/handbooks/ecss-e-hb/ECSS-E-HB-32-20_Part1A.pdf | Open | 2026-12-01 | Material property data and design methods for metals, composites and sandwich (Ch. 3, 6, App. A). |
| ECSS-E-HB-32-21 | ECSS, *Space engineering — Adhesive bonding handbook*, ECSS-E-HB-32-21A, 20 March 2011. | https://ecss.nl/hbs/active-handbooks/active-engineering-handbooks/ | Open | 2026-12-01 | Bonded joints, staking of components (Ch. 7). |
| ECSS-E-HB-32-22 | ECSS, *Space engineering — Insert design handbook*, ECSS-E-HB-32-22A, 20 March 2011. | https://ecss.nl/hbs/active-handbooks/active-engineering-handbooks/ | Open | 2026-12-01 | Inserts in sandwich panels (Ch. 6, 7). |
| ECSS-E-HB-32-23 | ECSS, *Space engineering — Threaded fasteners handbook*, ECSS-E-HB-32-23A Rev.1, 6 February 2023. | https://ecss.nl/home/ecss-e-hb-32-23a-rev-1-threaded-fasteners-handbook-6-february-2023/ | Open | 2026-12-01 | Bolted joint analysis: preload scatter, joint stiffness, separation, slip, thread shear (Ch. 7; TOOLS boltjoint). |
| ECSS-E-HB-32-24 | ECSS, *Space engineering — Buckling of structures*, ECSS-E-HB-32-24A, 24 March 2010. | https://ecss.nl/hbs/active-handbooks/active-engineering-handbooks/ | Open | 2026-12-01 | Column, plate and shell buckling, knock-down factors (Ch. 5, 6). |
| ECSS-E-HB-32-25 | ECSS, *Space engineering — Mechanical shock design and verification handbook*, ECSS-E-HB-32-25A, 14 July 2015. | https://ecss.nl/wp-content/uploads/2015/07/ECSS-E-HB-32-25A(14July2015).pdf | Open | 2026-12-01 | Shock environments, SRS, attenuation with distance and joints, shock testing (Ch. 9, 13). |
| ECSS-E-HB-32-26 | ECSS, *Space engineering — Spacecraft mechanical loads analysis handbook*, ECSS-E-HB-32-26A, 19 February 2013. | https://ecss.nl/hbstms/ecss-e-hb-32-26a-spacecraft-mechanical-loads-analysis-handbook/ | Open | 2026-12-01 | Loads cycle, quasi-static and dynamic loads, notching, random response (Ch. 2, 8, 9). |
| ECSS-Q-ST-70-02 | ECSS, *Space product assurance — Thermal vacuum outgassing test for the screening of space materials*, ECSS-Q-ST-70-02C, 15 November 2008. | https://ecss.nl/standard/ecss-q-st-70-02c-thermal-vacuum-outgassing-test-for-the-screening-of-space-materials/ | Open | 2026-12-01 | Outgassing screening (TML, RML, CVCM) behind the CDS 1.0 % / 0.1 % limits (Ch. 3). |
| ECSS-Q-ST-70-36 | ECSS, *Space product assurance — Material selection for controlling stress-corrosion cracking*, ECSS-Q-ST-70-36C, 6 March 2009. | https://ecss.nl/standards/active-standards/ | Open | 2026-12-01 | SCC classes of aluminium alloys and tempers (7075-T6 vs T73/T7351) (Ch. 3). |
| ECSS-Q-ST-70-46 | ECSS, *Space product assurance — Requirements for manufacturing and procurement of threaded fasteners*, ECSS-Q-ST-70-46C Rev.1, 6 March 2009. | https://ecss.nl/standards/active-standards/ | Open | 2026-12-01 | Fastener procurement and traceability (Ch. 7). |
| ECSS-Q-ST-70-71 | ECSS, *Space product assurance — Materials, processes and their data selection*, ECSS-Q-ST-70-71C Rev.1, 15 October 2019. | https://ecss.nl/standards/active-standards/ | Open | 2026-12-01 | Material and process selection data (Ch. 3). |

## B. NASA standards, handbooks and reports

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| GEVS | NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000B, 28 April 2021. | https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf | Open (US government work) | 2026-12-01 | Read: Table 2.2-2 test factors/durations (protoflight structural 1.25 × limit; random limit + 3 dB, 1 min/axis; sine 1.25 × limit at 4 oct/min; analysis-only FoS 2.0/2.6); Table 2.2-3 design FoS (metallic yield 1.25, ultimate 1.4 static; random 1.6/1.8 on 3σ peaks); Table 2.4-3 generalised random (14.1/10.0 g rms); Table 2.4-4 workmanship (6.8 g rms); §2.4.3 sine sweep, notching, Q 10–20 SRS/Q method. NUMBERS H3, H6. Ch. 2, 4, 9, 13. |
| NASA-STD-5001 | NASA, *Structural Design and Test Factors of Safety for Spaceflight Hardware*, NASA-STD-5001B w/Change 3, 6 August 2014 (Change 3, 24 October 2022). | https://standards.nasa.gov/sites/default/files/standards/NASA/B-w/CHANGE-3/3/2022-10-24-NASA-STD-5001B-w-Change-3-Approved.pdf | Open | 2026-12-01 | Read: Table 1 metallic (protoflight ultimate 1.4, yield 1.25, qualification test factor 1.2); Table 2 composite/bonded. NUMBERS H6.6. Ch. 4. |
| NASA-STD-5002 | NASA, *Load Analyses of Spacecraft and Payloads*, NASA-STD-5002 Revision B, 10 March 2026. | https://standards.nasa.gov/standard/NASA/NASA-STD-5002 | Open | 2026-12-01 | Loads-analysis cycle, coupled loads analysis, load combination (Ch. 2, 8). |
| NASA-STD-5019 | NASA, *Fracture Control Requirements for Spaceflight Hardware*, NASA-STD-5019A w/Change 4, 1 February 2016 (Change 4, 12 July 2024). | https://standards.nasa.gov/standard/NASA/NASA-STD-5019 | Open | 2026-12-01 | Fracture control (NASA equivalent to ECSS-E-ST-32-01) (Ch. 3, 12). |
| NASA-STD-5020 | NASA, *Requirements for Threaded Fastening Systems in Spaceflight Hardware*, NASA-STD-5020B, 6 August 2021 (revalidated 2025). | https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2021-08-06-nasa-std-5020b_final.pdf | Open | 2026-12-01 | Bolt preload, separation and strength analysis requirements (Ch. 7). |
| NASA-STD-6016 | NASA, *Standard Materials and Processes Requirements for Spacecraft*, NASA-STD-6016C w/Change 1, 30 September 2021 (Change 1, 15 November 2023). | https://standards.nasa.gov/standard/NASA/NASA-STD-6016 | Open | 2026-12-01 | Materials and processes control (NASA counterpart of ECSS-Q-ST-70-71) (Ch. 3). |
| NASA-STD-7001 | NASA, *Payload Vibroacoustic Test Criteria*, NASA-STD-7001 Revision C, 14 July 2026. | https://standards.nasa.gov/standard/NASA/NASA-STD-7001 | Open | 2026-12-01 | Vibroacoustic test criteria and margins (Ch. 13). Content to be read when Ch. 13 is drafted. |
| NASA-STD-7003 | NASA, *Pyroshock Test Criteria*, NASA-STD-7003A, approved 20 December 2011. | https://mechanical-engineering.gsfc.nasa.gov/NASA-STD-7003A%20Pyroshock%20Standards.pdf | Open | 2026-12-01 | Read: Table 1 margins (externally induced: MEFE + 3 dB qualification/protoflight, 1.4 × MEFE); SRS with Q = 10. Ch. 9, 13. |
| NASA-HDBK-7005 | NASA, *Dynamic Environmental Criteria*, NASA-HDBK-7005, 13 March 2001. | https://www.vibrationdata.com/tutorials2/NASA7005.pdf | Open (US government work; copy hosted by vibrationdata.com) | 2026-12-01 | Title page read. Definitions of dynamic environments, SRS via SDOF oscillator, statistical derivation of maximum expected environments (Ch. 2, 9). |
| NASA-TM-106943 | J. A. Chambers, *Preloaded Joint Analysis Methodology for Space Flight Systems*, NASA TM-106943, NASA Lewis (Glenn) Research Center, December 1995. NTRS 19960012183. | https://ntrs.nasa.gov/citations/19960012183 | Open | 2026-12-01 | Bolted joint preload, stiffness (load-introduction) factor, separation and combined loading (Ch. 7; TOOLS boltjoint benchmark). |
| NASA-RP-1228 | R. T. Barrett, *Fastener Design Manual*, NASA Reference Publication 1228, NASA Lewis Research Center, March 1990. NTRS 19900009424. | https://ntrs.nasa.gov/citations/19900009424 | Open | 2026-12-01 | Fastener materials, torque–preload, thread strength, locking methods; worked examples (Ch. 7; TOOLS benchmark). |
| NASA-SP-160 | A. W. Leissa, *Vibration of Plates*, NASA SP-160, 1969. NTRS 19700009156. | https://ntrs.nasa.gov/citations/19700009156 | Open | 2026-12-01 | Plate natural-frequency solutions for many boundary conditions (Ch. 6; H4 closed form; TOOLS handcalc and fe-route benchmarks). |
| NASA-SP-8007 | V. I. Weingarten, P. Seide and J. P. Peterson, *Buckling of Thin-Walled Circular Cylinders*, NASA SP-8007, revised August 1968. NTRS 19690013955. | https://ntrs.nasa.gov/citations/19690013955 | Open | 2026-12-01 | Shell buckling and knock-down factors (Ch. 5 tank and tube members). |
| NASA-SOA-6 | NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, Chapter 6 "Structures, Materials, and Mechanisms", NASA Ames Research Center, 2026 web edition (PDF file 6-soa-structures-2026-final). | https://www.nasa.gov/smallsat-institute/sst-soa/structures-materials-and-mechanisms/ | Open | 2026-12-01 | Read: Table 6-1 CubeSat standard structure masses (6U 0.916–1.94 kg); mechanism types incl. burn wire, hinges, HDRMs; reliability considerations; additive manufacture. Ch. 1, 3, 11. |
| NASA-OUTGAS | NASA Goddard, *Outgassing Database* (ASTM E595 screening data). | https://outgassing.nasa.gov/ | Open | 2026-12-01 | Material TML/CVCM data named by CDS 2.1.7 (Ch. 3). |
| NASA-CUBESAT101 | NASA CubeSat Launch Initiative, *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, revision dated October 2017. | https://www.nasa.gov/wp-content/uploads/2017/03/nasa_csli_cubesat_101_508.pdf | Open | 2026-12-01 | §6.9.2 dynamic environment testing; practical lessons (burn-wire lines loosening in vibration) (Ch. 11, 13). |

## C. Launch, deployer and CubeSat specifications

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| CDS-14.1 | The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 9 February 2022 (with CubeSat Specification Drawings). | https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf | Open | 2026-12-01 | Read: 2.1.7 TML ≤ 1.0 %, CVCM ≤ 0.1 %; 2.2.10 Table 1 (6U 12.00 kg typical maximum; larger by agreement); 2.2.11 Table 2 CG (6U ±4.5/±2/±7 cm); 2.2.12 aluminium alloys 7075/6061/6082/5005/5052; 2.2.13 hard anodise; §3 testing to launch-provider levels, GEVS/SMC-S-016 as guides; Table 3 dispensers. NUMBERS H1, H1b. Ch. 1, 2, 3. |
| SPX-RPUG | Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026. | https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf | Open (free download; copyright SpaceX, no reproduction of tables) | 2026-12-01 | Read: §4.1.1 no elastic modes below 40 Hz, Q 10–50; Table 4-1 dispenser-with-CubeSats QS 10 g axial / 17 g lateral; Table 4-2 sine MPE 1.4/1.5 g 5–100 Hz; Table 4-5 shock SRS (Q = 10); Table 4-6 random MPE 5.57 g rms; Tables 6-1/6-2 test levels (containerised CubeSat protoflight random at MPE, 1 min/axis). NUMBERS H3, H6.7. Ch. 2, 13. Values cited, tables redrawn from the numbers only. |
| EXOPOD-NOVA | Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024. | https://exolaunch.com/documents/EXOpod_Nova_User_Manual_June_2024.pdf | Open (free download; copyright Exolaunch) | 2026-12-01 | Read: §2.3 6U vs 6UXL rail lengths (340.5 / 365.9 mm); Table 1 maximum masses (6U 14.0 kg, 6UXL 16.0 kg); Table 2 CG limits; §2.5 tip-off below 10 °/s; §3.6 coupled deployer modelling not recommended, transfer functions from tests; §4.2.1 rail clamping force 1431–4365 N for a 6U. NUMBERS H1. Ch. 2, 5, 8. |

## D. Open papers

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| PIGNATELLI-2018 | D. Pignatelli, R. Nugent, J. Puig-Suari and J. Carnahan, "Update on Improving Launch Vibration Environments for CubeSats", Proceedings of the AIAA/USU Conference on Small Satellites, Logan, UT, 2018 (session "Space Access"). | https://digitalcommons.usu.edu/smallsat/2018/all2018/309/ | Open | 2026-12-01 | Dispenser isolation and transmissibility, model-test correlation of dispenser environments (Ch. 2, 8). |
| LISY-2023 | C. Lisy, L. Hu, L. Shoemaker, S. Palo and W. Lohmeyer, "The Design, Analysis and Testing of Low Cost Dual Deployable Solar Panels for Small Satellite Missions", AIAA/USU Conference on Small Satellites, SSC23-WP1-16, 2023. | https://digitalcommons.usu.edu/smallsat/2023/all2023/239/ | Open | 2026-12-01 | Dual-deployable panel design under a 10 g rms random requirement; stowed-envelope constraints (Ch. 6, 11). |
| FLORIO-2024 | A. Florio, "Low-Cost Hold-Down and Release Mechanism for Small Satellite Deployable Solar Wings", AIAA/USU Conference on Small Satellites, 2024, doi:10.15142/x72s-jr30. | https://digitalcommons.usu.edu/smallsat/2024/all2024/107/ | Open | 2026-12-01 | Two-segment wing HDRM with cup-and-cone, preloaded bolt; FEA margins, thermal deployment, vibration with negligible frequency shift (Ch. 11 case study). |
| TULLINO-2021 | S. K. Tullino, E. D. Swenson and J. L. M. Tullino, "Validating Deployment Dynamics of the Canisterized Satellite Dispenser (CSD)", AIAA/USU Conference on Small Satellites, 2021. | https://digitalcommons.usu.edu/smallsat/2021/all2021/113/ | Open | 2026-12-01 | Ejection dynamics and tip-off of a CubeSat dispenser (Ch. 2, 11). |
| PERUMAL-2021 | R. P. Perumal, H. Voos, F. Dalla Vedova and H. Moser, "Small Satellite Reliability: A Decade in Review", AIAA/USU Conference on Small Satellites, SSC21-WKIII-02, 2021. | https://digitalcommons.usu.edu/smallsat/2021/all2021/244/ | Open | 2026-12-01 | Failure statistics including deployment failures, motivating mechanism verification (Ch. 11). Paper number confirmed in NASA-SOA-6 reference (14). |
| CARDIN-2021 | J. Cardin, J. Hsu and J. Sorathia, "Proto-Flight Testing of a Green Monopropellant Integrated Propulsion System", AIAA/USU Conference on Small Satellites, SSC21-XI-08, 2021. | https://digitalcommons.usu.edu/smallsat/2021/all2021/210/ | Open | 2026-12-01 | Environmental test of a green-monopropellant module of the EOSAT-1 class (Ch. 12, 13). Content to be read when drafting. |

## E. Open course material

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| MIT-16.20 | P. A. Lagace, *16.20 Structural Mechanics*, MIT OpenCourseWare, Fall 2002. | https://ocw.mit.edu/courses/16-20-structural-mechanics-fall-2002/ | Open (CC BY-NC-SA) | 2026-12-01 | Beam, plate, torsion, buckling and composite theory at the level of Ch. 5–6 (cited, not reproduced; licence NC is incompatible with copying into a CC BY book). |
| MIT-16.851 | D. Miller and J. Keesee, *16.851 Satellite Engineering*, MIT OpenCourseWare, Fall 2003. | https://ocw.mit.edu/courses/16-851-satellite-engineering-fall-2003/ | Open (CC BY-NC-SA) | 2026-12-01 | Spacecraft structures lecture context (Ch. 1, 2). Cited only. |

## F. Public hardware datasheets

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ENDUROSAT-6UDSA | EnduroSat, *6U Deployable Solar Array* product page and datasheet (accessed 2026-12-01). | https://www.endurosat.com/products/6u-deployable-solar-array/ | Open | 2026-12-01 | Double-deployable panel 209 × 342 × 10 mm, 1065 g; Z or X/Y hinge options; RBF inhibit. Confirms `geometry.yaml` / `tcs.yaml` wing values (NUMBERS H4.1–H4.2). Ch. 6, 11. |
| SIMERA-TRISCAPE100 | Simera Sense, *TriScape100* product page (xScape100 family; accessed 2026-12-01). | https://simera-sense.com/products/triscape100/ | Open | 2026-12-01 | Envelope 176.5 × 98.3 × 98.3 mm; mass 1.26 kg (±5 %). The configs use 1.1 kg (`eps.yaml`, `tcs.yaml`); discrepancy reported (EOSAT1_EXTENSIONS.md E-14, open question 3). Ch. 7, 12. |

## G. Open-source software documentation

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| CCX-2.24 | G. Dhondt, *CalculiX CrunchiX User's Manual*, version 2.24, 10 November 2026. | http://www.dhondt.de/ccx_2.24.pdf | Open (GPL software) | 2026-12-01 | Element library, *FREQUENCY, *STATIC, *MODAL DYNAMIC, *STEADY STATE DYNAMICS; §5.1 cantilever beam example used as a tool benchmark (Ch. 10; TOOLS fe-route). |
| CALCULIX-SITE | G. Dhondt and K. Wittig, *CalculiX: A Free Software Three-Dimensional Structural Finite Element Program* (project site, version 2.24 announced). | http://www.dhondt.de/ | Open | 2026-12-01 | Solver distribution, SPOOLES/ARPACK dependencies (Ch. 10, App. B). |
| CODE-ASTER | EDF, *code_aster* project site and documentation. | https://code-aster.org/ | Open (GPL) | 2026-12-01 | Alternative open solver for cross-checking modal results (Ch. 10). |
| GMSH-4.15 | C. Geuzaine and J.-F. Remacle, *Gmsh Reference Manual*, Gmsh 4.15.2. | https://gmsh.info/doc/texinfo/gmsh.html | Open (GPL) | 2026-12-01 | Scripted geometry and meshing for the EOSAT-1 model (Ch. 10; TOOLS fe-route). |
| SALOME | SALOME platform, *The open-source platform for numerical simulation* (project site). | https://www.salome-platform.org/ | Open (LGPL) | 2026-12-01 | Pre/post-processing alternative used with code_aster (Ch. 10). |
| SCIPY-EIGH | SciPy developers, `scipy.linalg.eigh` reference, SciPy v1.18.0 manual. | https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.eigh.html | Open (BSD) | 2026-12-01 | Generalised symmetric eigenproblem for the lumped-mass modal tool (Ch. 8; TOOLS modal). |

## H. Closed sources — further reading only (no content drawn)

| Key | Citation | Access | Checked | Note |
|---|---|---|---|---|
| SARAFIN-SSM | T. P. Sarafin (ed.), *Spacecraft Structures and Mechanisms: From Concept to Launch*, Microcosm/Kluwer. | Closed | 2026-12-01 | Existence confirmed through its citation as reference (15) in NASA-SOA-6 (chapter by Phinney and Britton, "Developing Mechanisms", pp. 665–734). Listed as further reading in Ch. 1 and Ch. 11 only; edition and year to be confirmed against a library record before print. |

Count: 58 verified references (57 open, 1 closed further-reading) in sections A–H, plus MIL-HDBK-5J added by Chapter 3 (section I): 59 in all.

## Not yet verified — do not cite until checked

These were planned but could not be confirmed on 2026-12-01 because the shared web-search budget for the session ran
out; they are listed so the next pass checks them rather than citing from memory: NASA-HDBK-7004 (force-limited
vibration), NASA-STD-5017 (mechanisms; cited in NASA-SOA-6 ref. 16), NASA LSP-REQ-317.01 (LSP dispenser and CubeSat
requirements; the URL tried returned an empty file), Rocket Lab Electron Payload User's Guide and Canisterized Satellite
Dispenser payload specification, Arianespace Vega-C user's manual (URL tried returned 410), ISRO PSLV user's manual,
NASA TM-X-73305 *Astronautic Structures Manual*, the GSFC FEMCI book (link returned an HTML page), and any open
nichrome burn-wire release paper (for example in the Aerospace Mechanisms Symposium proceedings on NTRS).

## I. Additions and extensions recorded while drafting the chapters (merged at review, 2026-12-03)
The per-chapter source files in `analysis/SOURCES_ch*.md` are kept; their content is merged here. One new reference (MIL-HDBK-5J, Chapter 3); the other files extend the *Supports* column of entries above.

### I.3 From Chapter 3 (`analysis/SOURCES_ch03.md`)

#### New reference

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| MIL-HDBK-5J | US Department of Defense, *Metallic Materials and Elements for Aerospace Vehicle Structures*, MIL-HDBK-5J, 31 January 2003; maintained jointly by the FAA and DoD; cancelled and superseded by MMPDS-01. | https://everyspec.com/MIL-HDBK/MIL-HDBK-0001-0099/MIL_HDBK_5J_139/ | Open (free download from EverySpec; US government work) | 2026-12-01 (WebSearch + landing page fetched; title, date and cancellation status confirmed; the 67 MB PDF could not be fetched, so no values were read from it) | Ch. 3 §3.6 only, as the historical open source of A- and B-basis metallic allowables. No numbers are drawn from it. |

#### Extended "Supports" for an existing reference

| Key | What Chapter 3 now draws from it (read 2026-12-01 from the NTRS PDF, https://ntrs.nasa.gov/api/citations/19900009424/downloads/19900009424.pdf) |
|---|---|
| NASA-RP-1228 | Corrosion section: the unnumbered 36-item galvanic ranking (magnesium most active ... gold least; Al 2024 item 8, Al 7075 item 9, cadmium 7, passive 304/316 stainless 32/33, titanium 30, graphite 35, gold 36) and the rule that the anode should be the larger mass (Fig. 3.3, §3.7.3); A-286 produced up to 160 ksi, 220 ksi on special order, not susceptible to stress corrosion; 17-7PH and 17-4PH at 180–220 ksi stress-corrosion susceptible (§3.2.2, §3.3); torque formula T = KFd with K = 0.2 commonly assumed but "should not be used blindly" (WE 3.3); MoS₂ among lubricants usable in vacuum (§3.7.3); 2008 errata noting outgassing problems from the high vapour pressure of cadmium and zinc plating (§3.7.3). A-286 is not in the galvanic list; Fig. 3.3 places it with passive stainless steel as a stated assumption. |

#### Sources tried and not usable (do not cite until checked)

- ECSS-E-HB-32-20 Part 1A PDF (URL in SOURCES.md): the fetched file had no machine-readable text, so no property values were read from it. Chapter 3 cites it only for its scope (material data and design methods), as SOURCES.md does.
- NASA outgassing database (https://etd.gsfc.nasa.gov/capabilities/outgassing-database, redirected from outgassing.nasa.gov): searchable only interactively; no TML/CVCM entries could be retrieved by fetch. Worked example 3.2 therefore gives the screening record as a template (Table 3.2) instead of database values.

### I.11 From Chapter 11 (`analysis/SOURCES_ch11.md`)

No new references. Two existing entries were re-read on 2026-12-01 (WebFetch of the document) and their *Supports*
column should be extended as below when the editor merges.

| Key | Citation | URL | Access | Checked | Supports (addition) |
|---|---|---|---|---|---|
| ECSS-E-ST-33-01 | ECSS, *Space engineering — Mechanisms*, ECSS-E-ST-33-01C Rev.2, 1 March 2019. | https://ecss.nl/wp-content/uploads/2019/05/ECSS-E-ST-33-01C-Rev.2(1March2019).pdf | Open | 2026-12-01 | Symbols of clause 4.7.5.3.1d: I inertial, S spring, HM magnetic, FR friction, HY hysteresis, HA harness/other, HD adhesion; T_D inertial resistance from the customer's worst-case acceleration; T_L deliverable output torque. Table 4-2 measured factors 1.1 (I, S, HM), 1.5 (FR, HY, HA), 3 (HD). Clause 4.7.5.3.1a/b (whole life, full travel, worst case incl. vacuum, temperature, zero g); 4.7.5.3.2f (spring redundancy); 4.7.5.4.3d, i (latch capture range, latch shock by analysis or test); 4.7.5.4.4c, f (end stops); 4.7.5.4.12a–e (redundant release actuators or duplicated heaters and supplies; cut elements verified by test; debris contained); 4.8.3.3.5 (release and end shocks tested). The PDF text extraction garbles the T_min equation; the form used (2 × factored sum + 1.25 T_D + T_L) agrees with SOURCES.md and should be checked against the typeset clause before print. Ch. 11. |
| EXOPOD-NOVA | Exolaunch GmbH, *EXOpod Nova User Manual*, Revision 1.2, June 2024. | https://exolaunch.com/documents/EXOpod_Nova_User_Manual_June_2024.pdf | Open | 2026-12-01 | §2.3 Table 1: maximum protrusion from rail 39.5 mm (X direction, 6U/6UXL column); 25.0 mm listed for the Y direction (column placement unclear in the extracted text; confirm in the typeset table or the mission ICD); 2 tuna cans for 6U/6UXL. §2.5: tip-off rates expected below 10 °/s in all axes; separation half-cone ±7.5°. Ch. 11 (MEC-08, WE 11.5). |

Software note for Chapter 10 (not a reference change): the analyses were run with CalculiX ccx 2.21 (Ubuntu
`calculix-ccx` package) and Gmsh 4.15.2 (PyPI `gmsh`); the chapter cites the ccx 2.24 manual (CCX-2.24), whose
keywords used here (`*SHELL SECTION`, `*BEAM SECTION`, `*MASS`, `*SPRING` with `SPRING2`, `*RIGID BODY`, `*FREQUENCY`,
`*STATIC`, `*DLOAD ... GRAV` with `OP=NEW`, `*NODE FILE, OUTPUT=2D`, `*EL PRINT` S and ELSE) are unchanged.

### I.12 From Chapter 12 (`analysis/SOURCES_ch12.md`)

No new references. Content read on 2026-12-01 from references already in SOURCES.md:

| Key | What Chapter 12 now draws from it |
|---|---|
| ECSS-E-ST-32-02 | Read from the PDF https://ecss.nl/wp-content/uploads/2025/10/ECSS-E-ST-32-02C-Rev.2(15October2025).pdf (issue 15 October 2025): Table 4-1 (unmanned) minimum factors: metallic pressure vessel proof 1.25 / burst 1.5; metallic pressurised structure 1.1 / 1.25; lines and fittings < 38 mm 1.5 / 4.0, ≥ 38 mm 1.5 / 2.5; other metallic pressure components 1.5 / 2.5; sealed containers and non-hazardous batteries 1.25 / 1.5; hazardous-fluid containers 1.5 / 2.5. Definitions 3.2.14 (design burst pressure = MDP × burst factor), 3.2.41 (proof pressure = MDP × proof factor), 3.2.36 (pressure vessel: ≥ 19 310 J, or ≥ 0.69 MPa, or ≥ 0.10 MPa with hazardous release), 3.2.26 (leak-before-burst, not a protection against over-pressure). Clause 4.3.2.3 (acceptance of every flight PV: NDI, proof, leak, NDI incl. welds); 4.3.2.2 (qualification articles with design-burst test); 4.2.3.6 (pressure-cycle log); fatigue scatter factor 5. MDP itself is defined by reference to ECSS-E-ST-32. |
| CDS-14.1 | Clauses 2.1.3 (propulsion designed, integrated and tested to the range-safety manual named there), 2.1.4 (at least three inhibits for propulsion), 2.1.6 (hazardous materials); no pressure-vessel clause of its own (read via the redirected PDF https://static1.squarespace.com/static/5418c831e4b0fa4ecac1bacd/t/62193b7fc9e72e0053f00910/1645820809779/CDS+REV14_1+2022-02-09.pdf). |

### I.13 From Chapter 13 (`analysis/SOURCES_ch13.md`)

No new references. Content read on 2026-12-01 from references already in SOURCES.md:

| Key | What Chapter 13 now draws from it |
|---|---|
| ECSS-E-ST-10-03 | Table 4-1 test tolerances (random PSD −1/+3 dB 20–1000 Hz, ±3 dB 1000–2000 Hz, overall g rms ±10 %; sine amplitude ±10 %, frequency ±2 % or 1 Hz, sweep rate ±5 %; static −0/+10 %; shock SRS −3/+6 dB); clause 4.5.4c (protoflight: qualification levels, acceptance durations); Tables 6-2/6-4/6-6 (element qualification, acceptance and protoflight levels and durations, sine at 2 and 4 oct/min, 5–100 Hz; shock by device actuation without margin); clauses 6.5.2.5, 6.5.2.7, 6.5.2.8 (resonance search before and after: frequency shift < 5 %, amplitude shift < 20 % for modes above 10 % effective mass; acoustic low-level run −8 dB, amplitude < 40 %); 6.5.2.7 f and 6.5.2.8 d (notching approved by customer and launcher authority); 6.5.2.8 f (automatic protection). |
| CDS-14.1 | Section 3: 3.1.1 random vibration to launch-provider levels; 3.3.1.1 shock typically not required; 3.5.1–3.5.3 qualification, protoflight (no disassembly without waiver), acceptance in the dispenser. |

## J. Review verification log, 2026-12-03

Re-checked at review by fetching the landing page or document record: PERUMAL-2021 (title, four authors, SSC21-WKIII-02),
CARDIN-2021 (title, authors; paper number SSC21-XI-08 added), TULLINO-2021 (title; third author Jessica L. Marshall
Tullino, cited as J. L. M. Tullino), FLORIO-2024 (sole author A. Florio; doi:10.15142/x72s-jr30), LISY-2023 (five authors,
SSC23-WP1-16), PIGNATELLI-2018 (four authors), NASA-STD-5002 (Revision B, 10 March 2026), MIL-HDBK-5J (31 January 2003,
cancelled, equivalent to MMPDS-01), SIMERA-TRISCAPE100 (1.26 kg ±5 %, 176.5 × 98.3 × 98.3 mm) and ENDUROSAT-6UDSA
(209 × 342 × 10 mm, 1065 g). All matched the entries above. No entry in sections A–I is marked unverified; the planned
sources in "Not yet verified" remain uncited. SIMERA-TRISCAPE100 is now cited in Appendix E (S1-DR-10); NASA-STD-7001 is
listed but not cited in the chapters.

## K. Sources added on 15 December 2026 (GenCube research review)

These entries support the corrected board model of Chapter 6, finding S1-DR-12, §7.6, the new §12.5 and the reworded
shock basis. They were read by the series research pass of 15 December 2026 (files 03, 10 and 14 of the review), mostly
by text extraction; the author has not yet opened each document. Values that rest on them carry a "to be confirmed"
marker in the chapters where the research itself marks them second-hand or unconfirmed.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| PC104-SPEC | PC/104 Consortium, *PC/104 Specification*, Version 2.6. | https://pc104.org/wp-content/uploads/2015/02/PC104_Spec_v2_6.pdf | Open | 2026-12-15 (research pass; drawing dimensions did not extract) | Outline 3.550 × 3.775 in (90.17 × 95.89 mm); four mounting holes of 0.125 in on 0.250 in pads; 0.600 in spacers. Hole coordinates were taken from two open KiCad boards (SatNOGS COMMS v0.3, AcubeSAT OBC), which agree within 0.02 mm, and from LIBRECUBE-BOARD, since the Consortium drawing did not extract |
| LIBRECUBE-BOARD | LibreCube, *Board specification* (v1.1 figure). | https://librecube.codeberg.page/docs/standards/board_specification/ | Open | 2026-12-15 (research pass; figure read as an image) | 90 × 96 mm outline; holes at (5, 5), (85, 5), (9, 91), (82.5, 91) mm, 3.2 mm; 16 mm pitch; 8.5 mm top and 4.5 mm bottom part heights |
| LIBRECUBE-LC2101 | LibreCube, *LC2101 1U structure*, CERN-OHL-W. | https://codeberg.org/LibreCube-Components/LC2101 | Open | 2026-12-15 (research pass) | Open frame holding PC/104-style boards on rods with spacers |
| ISO-17981 | ISO, *Space systems — Cube satellite (CubeSat) interface*, ISO 17981:2024; read as the FDIS sample only (full text is paid). | https://cdn.standards.iteh.ai/samples/85136/be456e86ab2747efae0ff93f3372f622/ISO-FDIS-17981.pdf | Sample open; standard paid | 2026-12-15 (research pass) | Envelope 95.89 × 90.17 mm; four holes of 3.2 mm or larger; 6.4 mm keep-out circle; top-side height 11 mm; clause 5.1.1, a unit fixed by poles through its holes or to the structure and not relying on other units |
| GOMSPACE-6U-MK2 | GomSpace, *NanoStructure 6U Mk2* manual. | https://gomspace.com/wp-content/uploads/2026/01/gs-man-nanostructure-6u-Mk2-EXT.pdf | Open | 2026-12-15 (research pass) | Stack on four 3.0 mm rods with spacers and washers, assembly order; §7.1 torques: M2 into screw-lock helicoil 0.51 N·m (0.44–0.57), M2.5 into screw-lock helicoil 0.97 N·m (0.83–1.11), M3 without helicoil 1.22 N·m (0.98–1.47); locking feature on every screw, thread-locking compound on the rods |
| ISIS-STS-OPTIONS | ISISPACE, *Structure Family Option Sheet*, ISIS-STS-OS-0001, issue 02_00. | https://www.isispace.nl/wp-content/uploads/2021/04/ISIS-STS-OS-0001-Structure_Family_Option_Sheet-02_00.pdf | Open | 2026-12-15 (research pass) | PC/104 stacks on rods; separate symmetrical 94 × 94 mm pattern; spacer sets in 1 mm steps; 2U-high stacks for 6U and larger; 15 mm board height from the vendor's board data |
| PUMPKIN-CSK | Pumpkin, Inc., *CubeSat Kit PCB Specification* (rev. A5) and structure page. | https://www.cubesatkit.com/docs/CSK_PCB_Spec-A5.pdf ; https://www.cubesatkit.com/content/structure.html | Open | 2026-12-15 (research pass) | Hole locations on the 3.550 × 3.775 in outline; 7 mm top and 4 mm underside part heights; 15 mm pitch; standoff chain from the motherboard with mid-plane standoffs |
| SAMTEC-QUAL | Samtec, design qualification test report 114326, SQW/TMM (2 mm) family. | https://suddendocs.samtec.com/testreports/114326_report_rev_1_qua.pdf | Open | 2026-12-15 (research pass) | Random vibration 7.56 g rms, 2 h per axis. A sister family of the 2.54 mm stack connector; no report for the stack connector itself was found |
| BRUMMITT-2010 | M. Brummitt, master's thesis on CubeSat vibration testing, California Polytechnic State University, San Luis Obispo, 2010. Title to be confirmed. | https://core.ac.uk/download/19142918.pdf | Open | Not opened; values second-hand through the research pass | Bare PC/104 board on four corner screws 397.5 Hz; populated board about 270 Hz; single board on standoffs 282.5 Hz; two-board stack 332.5–335 Hz. Used for the 270–500 Hz range with ISTSat-1 and SphinX-NG values quoted in the same research file |

Additions to the *Supports* column of existing entries:

| Key | Addition |
|---|---|
| CDS-14.1 | Appendix B drawings read as page images on 2026-12-15: CDS-14-004 (3U, length 340.5), CDS-14-007 (6U, 100.0 × 226.3, length 366.0), CDS-14-008 (12U, 226.3 × 226.3, length 366.0); general tolerance ±0.1 mm. Table 1 masses 2.00, 3.00, 4.00, 6.00, 12.00, 24.00 kg. The CDS has no "XL" term. The 1U and 2U lengths in Table D.2 come from EXOPOD-NOVA and are marked to be confirmed against the CDS drawings |
| EXOPOD-NOVA | Table 1 rail length ±0.5 mm: 1U 113.5, 2U 227.0, 3U 340.5, 6U 340.5, 6UXL 365.9, 12U 340.5, 12UXL 365.9; maximum mass 1U 2.5, 2U 4.5, 3U 7.0, 6U 14.0, 6UXL 16.0, 12U 26.0 kg. The manual designates 340.5 mm as its standard 3U/6U/12U length. Protrusion: the research pass reads 25.0 mm (1U to 4U) and 39.5 mm (6U and larger) as size classes; Chapter 11 keeps the smaller value until the table is read again |
| SPX-RPUG | §6.1 and Table 6-2 (containerised CubeSats), as extracted by the research pass: random qualification MPE + 3 dB for 2 min per axis, protoflight and acceptance MPE for 1 min per axis; shock advised, protoflight MPE + 3 dB with two hits per axis; qualification by standalone analysis, by similarity or at sub-assembly level excluded. Marked to be checked against the guide in Chapters 2 and 13, Appendix E and E-05 |
| NASA-STD-5020 | At least one locking feature independent of preload on every threaded fastening system; liquid locking compounds need a validated process verified on witness specimens (§7.6, §12.5.2) |

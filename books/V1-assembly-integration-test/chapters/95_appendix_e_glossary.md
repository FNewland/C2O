# Appendix E — Glossary: ECSS Terms and Their NASA Equivalents

This book uses ECSS terminology first and gives the NASA term once where the two differ. The glossary collects those pairs and the other AIT terms the chapters rely on. Definitions are paraphrased from the standard named in the source column; where the two traditions use different words for the same idea, both are given, and where the ideas themselves differ, the difference is stated. ECSS definitions come mainly from ECSS-E-ST-10-02C Rev.1 (verification) and ECSS-E-ST-10-03C Rev.1 §3.2 (testing); NASA usage from GSFC-STD-7000B (GEVS), GSFC-STD-1000 and the NASA Systems Engineering Handbook.

## E.1 Verification and its methods

| Term (ECSS) | Meaning | NASA equivalent or note | Source |
|---|---|---|---|
| Verification | Process that shows, with objective evidence, that a product meets its specified requirements | Same word; NASA's "product verification" process | ECSS-E-ST-10-02; NASA-SEH |
| Validation | Process that shows the product fulfils its intended use in its intended environment; for operations, that the operations products work with the flight system | Same word; NASA "product validation" | ECSS-E-ST-10-02; ECSS-E-ST-70; NASA-SEH |
| Test | Verification by measuring product performance under specified conditions, physical or simulated | Same | ECSS-E-ST-10-02; GEVS |
| Analysis | Verification by theoretical or empirical evaluation (calculation, simulation, similarity) | Same; similarity is sometimes listed separately | ECSS-E-ST-10-02 |
| Review of design | Verification by checking records (drawings, datasheets, reports) that show the design meets the requirement | No direct NASA method of this name; covered partly by inspection and analysis | ECSS-E-ST-10-02 |
| Inspection | Verification by visual or dimensional examination of physical characteristics | Same | ECSS-E-ST-10-02 |
| (no ECSS method) | – | Demonstration: verification by operating the product to show a capability without detailed measurement; ECSS folds it into test | NASA-SEH |
| Verification control document (VCD) | The record of every requirement with its methods, levels, stages, close-out references and status; an ECSS DRD (ECSS-E-ST-10-02 Annex B) | Verification matrix, verification cross-reference matrix | ECSS-E-ST-10-02 |
| Verification level | Product-tree level at which a requirement is verified: equipment, subsystem, element, system | Assembly level ("component", "subsystem", "payload" in GEVS) | ECSS-E-ST-10-02; GEVS |
| Verification stage | Life-cycle period in which verification is done: qualification, acceptance, pre-launch, in orbit | Similar phases; GEVS speaks of qualification and acceptance programmes | ECSS-E-ST-10-02 |

## E.2 Models and levels

| Term (ECSS) | Meaning | NASA equivalent or note | Source |
|---|---|---|---|
| Model philosophy | The set of physical and software models a project builds and what each verifies | Same idea, often called "hardware matrix" or test philosophy | ECSS-E-ST-10-02 |
| Engineering model (EM) | Flight-representative in form, fit and function, not in quality; used for functional and interface verification | Engineering test unit (ETU), engineering development unit (EDU) | ECSS-E-ST-10-02 |
| FlatSat | Engineering units spread on a bench with a representative harness | Same word in small-satellite practice | Chapter 3 |
| Qualification model (QM) | Flight-standard unit tested at qualification levels and durations, not flown | Qualification unit; "prototype" in GEVS | ECSS-E-ST-10-02; GEVS |
| Protoflight model (PFM) | The flight unit, tested at qualification levels for acceptance durations | Protoflight | GEVS; ECSS-E-ST-10-02 |
| Flight model (FM) | Flight unit tested at acceptance levels after a separate qualification | Flight unit | ECSS-E-ST-10-02 |
| Software validation facility | A software model of the spacecraft running the flight database, used to validate procedures and software | Software test bed, operational simulator | Chapter 7; ECSS-E-ST-70 |
| Product categories A–D | Heritage classes that set how much qualification a unit needs, from off-the-shelf unchanged (A) to new design (D) | Heritage review; no single NASA scale | ECSS-E-ST-10-02 Table 5-1 |

## E.3 Levels, margins and environments

| Term (ECSS) | Meaning | NASA equivalent or note | Source |
|---|---|---|---|
| Maximum expected (predicted) environment | The highest level expected in service, set statistically from flight data; for random vibration typically P95/50 | Maximum predicted environment (MPE); maximum expected flight level (MEFL) | ECSS-E-ST-10-03; NASA-HDBK-7005 |
| Acceptance level and margin | Level that workmanship testing applies: the expected extreme increased by the acceptance margin | Acceptance level ("flight acceptance") | ECSS-E-ST-10-03 §3.2.3–3.2.4; GEVS |
| Qualification level and margin | Acceptance level increased by the qualification margin, to demonstrate design margin | Qualification level; GEVS sets it as MPE + 3 dB for random vibration | ECSS-E-ST-10-03 §3.2.19–3.2.20; GEVS |
| Workmanship test | Test to reveal manufacturing defects, independent of the flight environment | GEVS minimum workmanship level (6.8 grms random for components) | GEVS Table 2.4-4 |
| Test factor | Factor on limit load for a structural test: K_Q for qualification, K_A for acceptance | Test factor | ECSS-E-ST-32-10; NASA-STD-5001 |
| Notching | Reducing the input spectrum in a band to limit responses or forces to agreed values | Same | ECSS-E-ST-10-03 §3.2.15 |
| Temperature plateau, dwell time | Time at a test temperature after stabilisation criteria are met; dwell is the time to reach equilibrium from the start of stabilisation | Soak, plateau | ECSS-E-ST-10-03 §3.2.6, §3.2.29 |
| Temperature cycle | Transition from a temperature, through a range, back to the same temperature | Thermal cycle | ECSS-E-ST-10-03 §3.2.28 |
| grms | Root-mean-square acceleration of a random vibration spectrum, the square root of the area under its acceleration spectral density | Same | Appendix D |

## E.4 Functional testing

| Term (ECSS) | Meaning | NASA equivalent or note | Source |
|---|---|---|---|
| Full functional test (FFT) | Test of all functions in all modes, including back-up modes and transitions; at satellite level also called system functional test or integrated system test | Comprehensive performance test (CPT) | ECSS-E-ST-10-03 §3.2.8; GEVS §2.3.2 |
| Reduced functional test (RFT) | Subset of the FFT that checks the major functions quickly; synonym abbreviated functional test | Limited performance test (LPT) | ECSS-E-ST-10-03 §3.2.21; GEVS §2.3.3 |
| Performance test | Test that the item performs to its specification within its operational requirements | Same | ECSS-E-ST-10-03 §3.2.17 |
| Polarity test | Test of the sign of each functional chain from sensor to actuator (mainly AOCS); synonym sign test | Polarity or phasing test | ECSS-E-ST-10-03 §3.2.18 |
| Safe-to-mate | Pin-by-pin checks of a connector before it is first mated | Same | GSFC-STD-1000; Chapter 8 |
| Failure-free operation | Operating hours accumulated without failure, as a workmanship screen | GEVS asks for trouble-free hours, including hours at hot and cold in TVAC | GEVS §2.3.4, §2.6 |

## E.5 Ground support and test software

| Term (ECSS) | Meaning | NASA equivalent or note | Source |
|---|---|---|---|
| EGSE | Electrical ground support equipment: power supplies, umbilical, check-out terminal, special check-out equipment | Same | Chapter 7 |
| MGSE | Mechanical ground support equipment: fixtures, dollies, lifting devices, containers | Same | ECSS-Q-ST-20-08 |
| SCOE | Special check-out equipment for one function: power SCOE, RF SCOE | Same in European practice; "test set" | Chapter 7 |
| Check-out terminal | The computer that commands the item under test and monitors its telemetry; here the MCS of the simulator suite | Ground support computer, test conductor console | Chapter 7 |
| AIT limit set | Monitoring limits used during tests where test conditions intentionally exceed flight limits | No standard name | V1-X15 |
| System validation test (SVT) | Test in which the operations team commands the flight spacecraft with its own database and procedures | Mission readiness test, end-to-end test with the MOC | ECSS-E-ST-70; Chapter 13 |
| End-to-end test | Test of the whole chain from the operator through the ground segment and RF link to the spacecraft and back | Same; GEVS end-to-end compatibility test | GEVS §1.8, §2.9 |
| RF compatibility test | Test that the spacecraft radio and the ground station equipment work together across frequency, rate, level and Doppler | Same; NASA networks' compatibility test procedure | GEVS §1.7.1; Chapter 13 |

## E.6 Quality, nonconformance and documentation

| Term (ECSS) | Meaning | NASA equivalent or note | Source |
|---|---|---|---|
| Anomaly | Any departure from the expected result during a test | Same; "test discrepancy" | ECSS-E-ST-10-03 §4.3.4 |
| Nonconformance, NCR | A product that does not meet its specification, and the report that records it | Discrepancy report, problem/failure report (PFR) | ECSS-Q-ST-10-09 |
| NRB | Nonconformance review board, internal (supplier) or with the customer, that classifies and dispositions NCRs | Material review board (MRB) in US practice | ECSS-Q-ST-10-09 |
| Major and minor nonconformance | Major: affects form, fit, function, safety, reliability or interfaces, or needs a waiver; minor: none of these | Similar classes | ECSS-Q-ST-10-09 |
| Disposition | Decision on a nonconforming item: use as is, repair, rework, return to supplier, scrap | Same | ECSS-Q-ST-10-09 |
| Deviation, waiver | Deviation: authorised departure agreed before manufacture or test; waiver: acceptance after the fact of a product that does not meet a requirement | Same words | ECSS-M-ST-10; Chapter 14 |
| KIP, MIP | Key and mandatory inspection points, at which quality must inspect before work proceeds | Inspection hold points | ECSS-Q-ST-20; ECSS-E-ST-10-03 |
| Test specification (TSPE) | What is tested and why; an ECSS DRD | Test plan or test requirements | ECSS-E-ST-10-03 Annex B |
| Test procedure (TPRO) | Step-by-step instructions; becomes the as-run procedure | Test procedure | ECSS-E-ST-10-03 Annex C |
| As-run procedure | The procedure as executed, with every result, signature and departure | As-run | ECSS-E-ST-10-03 Annex C |
| Redline | A recorded correction to a procedure during execution that does not change the test's purpose | Same in US practice | Chapter 14 |
| Test report | Results, analysis, anomalies and verification close-out; an ECSS DRD | Test report | ECSS-E-ST-10-02 Annex C |
| Acceptance data package (ADP) | Documents delivered with an accepted product: as-built list, logbook, test reports, NCRs, waivers, certificates | End-item data package (EIDP) | ECSS-M-ST-10; Chapter 14 |
| As-built configuration | The product as actually built, with serials, software versions and rework | Same | ECSS-M-ST-40 |
| Configuration audits | Comparison of tested performance with requirements and of the built product with its design; in ECSS part of the QR and AR | Functional configuration audit (FCA), physical configuration audit (PCA) | ECSS-M-ST-10; Chapter 14 |

## E.7 Reviews

| Term (ECSS) | Meaning | NASA equivalent or note | Source |
|---|---|---|---|
| TRR | Test readiness review: decides whether a test may start | Same | ECSS-E-ST-10-03 §4.3.2.2 |
| PTR | Post-test review: declares the test complete and releases item and facility | Post-test review | ECSS-E-ST-10-03 §4.3.2 |
| TRB | Test review board: reviews the test report and concludes on the test objectives | No common NASA equivalent | ECSS-E-ST-10-03 §4.3.2 |
| QR | Qualification review: verification shows the design meets requirements with margins; record complete; waivers acceptable | System acceptance and qualification are often combined; no single NASA gate of this name | ECSS-M-ST-10 §4.4.3.6.3 |
| AR | Acceptance review: product free of workmanship errors, as-built matches as-designed, ADP complete, delivery authorised | Pre-ship review; acceptance review | ECSS-M-ST-10 §4.4.3.6.4 |
| ORR | Operational readiness review: procedures compatible with the flight system, teams ready, ground segment released | ORR | ECSS-M-ST-10 §4.4.3.6.5 |
| FRR, LRR | Flight readiness review before launch; launch readiness review immediately before launch | FRR; launch readiness review | ECSS-M-ST-10 §4.4.3.7 |
| CRR | Commissioning result review at the end of commissioning | Post-launch assessment review (PLAR) | ECSS-M-ST-10 §4.4.3.7.5 |
| Pre-shipment review | Review that the product may be shipped; not a named ECSS project review, often part of the AR | Pre-ship review | Chapter 15 |

## E.8 CubeSat and launch terms

| Term | Meaning | Source |
|---|---|---|
| Dispenser | The container on the launch vehicle that holds and releases one or more CubeSats (6U, 6UXL slots) | CDS-14.1; CDS-6U |
| Deployment switch | Switch actuated while the CubeSat is in the dispenser, disconnecting the power system from all powered functions | CDS-14.1 §2.3.2 |
| RBF pin | Remove-before-flight pin that cuts all power on the ground | CDS-14.1 §2.3.5 |
| Inhibit | A physical device between a power source and a hazard; a timer is not an independent inhibit | CDS-14.1 §2.3.7 |
| CAC | CubeSat acceptance checklist used at fit checks and integration | CDS-6U Appendix C |
| PPF | Payload processing facility at the launch site | SPX-RPUG §10.3 |
| Containerised CubeSat | A CubeSat flown inside a dispenser on a rideshare launch | SPX-RPUG |
| Separation timer | On-board timer started by deployment-switch release that holds deployables (and here transmitters) off; 1800 s on EOSAT-1 | `simulation.yaml`; V1-X16 |

---

## References

1. ECSS, *Space engineering — Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. [https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/](https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/)
2. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022, §3.2. [https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/](https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/)
3. ECSS, *Space project management — Project planning and implementation*, ECSS-M-ST-10C Rev.1, 6 March 2009. [https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/](https://ecss.nl/standard/ecss-m-st-10c-rev-1-project-planning-and-implementation/)
4. ECSS, *Space product assurance — Nonconformance control system*, ECSS-Q-ST-10-09C Rev.1, 1 March 2018. [https://ecss.nl/standard/24183](https://ecss.nl/standard/24183)
5. NASA Goddard Space Flight Center, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021. [https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf](https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf)
6. NASA, *NASA Systems Engineering Handbook*, NASA/SP-2016-6105 Rev 2, 2016. [https://www.nasa.gov/reference/systems-engineering-handbook/](https://www.nasa.gov/reference/systems-engineering-handbook/)
7. The CubeSat Program, Cal Poly SLO, *CubeSat Design Specification*, Rev. 14.1, 2022; *6U CubeSat Design Specification*, Rev. 1.0, 2018. [https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf](https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf)

---
title: "Assembly, Integration and Test — An Open Textbook on Verifying and Shipping a Small Spacecraft"
authors: "Franz Newland"
version: "OER edition 1.0 — 2027"
licence: "CC BY 4.0"
language: en
toc: true
---

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on assembly, integration and test (AIT): the work that takes a spacecraft from the end of its critical design review to its dispenser at the launch site. It covers how the evidence that a spacecraft is ready is planned, how the hardware is put together and checked at every join, how it is tested against the environments of launch and orbit, how the faults those tests find are handled, how the records are reviewed, and how the spacecraft and everything known about it are handed to the launch provider and the operations team. It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and will work on, or lead, the AIT of a small spacecraft, typically a university or start-up CubeSat.

It is volume V1 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, takes a mission from a need to a reviewed design and introduces verification as part of design. This book starts where the design is frozen. It ends at separation, where O1, *Spacecraft Mission Operations*, takes the spacecraft through launch and early orbit, commissioning and routine operations. Other volumes own the disciplines whose tests this book runs, and are referred to by number and title: S1, *Spacecraft Structures*, for structural analysis and margins; S2, *Spacecraft Thermal Control*, for the thermal design and the correlated model; S3 to S8 for the subsystems; P1, *Optical Payloads*, for the imager; V2, *Launch Interfaces and Procurement*, for the launch contract and the interface with the dispenser; D2, *Space Systems Engineering*, for requirements and configuration management; and D4, *Product Assurance and Reliability*, for the product assurance programme. This book owns the campaign, the facilities, the flow, the test levels it shares with S1 and S2, and the evidence chain from requirement to review.

The book makes one argument that a reader should be able to state at the end. The evidence that a spacecraft is ready comes from a planned chain, requirement to method to model to test level to procedure to result to nonconformance to review, and the software that runs the tests should be the software that will fly the mission, so that the chain does not break at the hand-over to operations. The open simulator and mission control system that fly EOSAT-1 are used throughout to show that reuse concretely.

**Part I — Planning the evidence (Chapters 1–3)** places AIT in the life cycle and names the reviews that open and close it, builds the verification plan and the verification control document for EOSAT-1, and derives the model philosophy and the test levels from the launch environment.

**Part II — The integration environment (Chapters 4–7)** plans the integration flow, the facilities and the schedule; sets up cleanliness, contamination control and protection against electrostatic discharge; covers handling, storage, transport and safe states; and turns the open mission control system into the electrical ground support equipment and test software.

**Part III — Testing the spacecraft (Chapters 8–12)** runs the electrical integration and functional tests, the mechanical campaign, thermal vacuum and thermal balance, the electromagnetic compatibility, RF self-compatibility and magnetic tests, and the deployment, mass-properties and alignment tests.

**Part IV — Proving the system and closing the loop (Chapters 13–14)** tests the whole chain end to end with the ground segment and the operations team, and handles the anomalies and nonconformances the campaign finds, the documents it produces and the reviews that accept it.

**Part V — To the launch site (Chapter 15)** ships the spacecraft, integrates it into its dispenser and hands it, with its records, to operations.

**Appendices.** Appendix A documents the test-level functions and the benchmark cases they reproduce; Appendix B is the EOSAT-1 verification control document with its status at the acceptance review; Appendix C gives templates for test specifications, procedures, reports, nonconformance reports and test readiness reviews; Appendix D derives the results the chapters use; Appendix E pairs the ECSS and NASA terms; and Appendix F is the register of design-review findings.

Every chapter opens with a short paragraph and a list of learning objectives and closes with a summary, problems and references; the answers to the numerical problems follow the problems. Most problems need a calculator or a spreadsheet; some ask you to run one of the book's analysis scripts with changed inputs.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg and a wet mass of 12.378 kg, flying a Sun-synchronous orbit at 513 km and 97.39° with a local time of ascending node of about 10:00. It carries an ocean-colour imager with a cooled focal plane, a 100 Wh lithium-ion battery on a 28.8 V bus, two deployable solar wings, four reaction wheels, magnetorquers and star trackers, a GPS receiver, an NPT30-I2-class iodine gridded-ion thruster with 0.378 kg of solid iodine, an S-band transceiver with a 1, 16 and 128 kbit/s rate ladder, and a separate UHF beacon. It has a design life of three years and is tracked by five high-latitude stations.

For this book EOSAT-1 also needs things a spacecraft in operation does not: a model philosophy (an electrical engineering model on a FlatSat, the protoflight model, and the simulator as software validation facility), a launch environment (a Transporter-class rideshare in an EXOpod Nova-class 6UXL dispenser slot, with the SpaceX rideshare guide's random vibration level of 5.57 grms as the maximum predicted environment), test levels derived from them (8.19 grms protoflight random, Chapter 3), and facilities to test in. These are defined once in the volume's extension register and marked `[EXTENSION]` where first used; values shared with other volumes come from the series baseline.

EOSAT-1 is the spacecraft of the author's open-source simulator and mission control system. The simulator's configuration is the authority for every EOSAT-1 value in the book, and the mission control system is used, in Chapter 7 and after, as the check-out terminal that commands the spacecraft in every test. Because the same software flies the mission in O1, a procedure validated on the protoflight model in Chapter 13 is the procedure the operations team flies after separation.

### Numbers

Every EOSAT-1 number comes from the simulator configuration frozen for this edition, from the series baseline, or from the volume's extensions, or is computed from them. Every computed number is produced by a short Python script in the volume's `analysis/` folder and recorded in its number logs with its inputs, its script and an independent check: a limiting case, a second method, a dimensional check or a published benchmark. Values that are assumed rather than computed are labelled as assumptions where they are used. Source lines under tables and figures name the script or the configuration file a value comes from.

### Design-review findings

Analysing a real configuration finds real problems, and this book does not hide them. Where the analysis shows a problem in the EOSAT-1 baseline (a margin that does not close, two values that disagree, a rule the configuration breaks), the chapter presents it as a design-review finding: what was found, the analysis behind it, the options, a recommendation and an owner. The twenty findings are numbered V1-DR-01 to V1-DR-20 and collected in Appendix F. They range from the mass that the thermal model does not account for (Chapter 1) and the bake-out temperature that the battery cannot survive (Chapters 2 and 5), through the thermal-vacuum temperatures and cycle count (Chapter 10), to the UHF beacon's inhibits and timer (Chapters 6 and 15) and the battery's energy against the 100 Wh figure of the 6U specification (Chapter 8). They are part of the teaching: a campaign that finds nothing has usually not looked.

### Using this book with the C2O tools

The book's calculations and examples use three kinds of open software.

- **The EOSAT-1 simulator and mission control system** (`sim/` in the C2O repository, GPL-3.0). Its mission control system provides telecommand encoding and verification, telemetry processing and limit checking, an archive, an automated procedure runner and a procedure audit tool. Chapter 7 configures it as the check-out terminal with an AIT limit set; Chapters 8, 13 and 14 use its procedures, its fault injection and its replay tools; Chapter 13 uses its link-budget tool as an independent check. Its `smo-link` gateway connects the control system to a remote spacecraft or station and is the pattern for the end-to-end tests.
- **The volume's analysis scripts** (`books/V1-assembly-integration-test/analysis/`). Each chapter's numbers come from scripts named `chNN_<topic>.py`, which read the simulator configuration directly and write a JSON file of their results. Run them from the repository root with Python 3, NumPy, SciPy, PyYAML and the `sgp4` package. Two of them are prototypes of C2O tools that this volume owns in the tool map: the test-level functions (`ch03_test_levels.py`, `ch14_retest_cycles.py`), from which the shared package `tools/testlevels/` (`c2o-testlevels`) was built alongside this edition, both validated in Appendix A; and the verification control document (`ch02_vcd_eosat1.py`, `ch92_vcd_status.py`), printed in Appendix B, which will become part of the requirements and verification tool.
- **The figure scripts** (`figures/scripts/`), one per figure, which read the analysis results and redraw the figures when the numbers change.

None of the software is needed to read the book. A reader who wants to check a number, change an assumption or apply a method to another spacecraft can do so by editing one input and rerunning one script.

### Conventions

The book uses SI units and British/Canadian spelling. ECSS terms are used first, with the NASA equivalent given once (Appendix E). Telecommands and telemetry reports of the ECSS Packet Utilisation Standard are written TC[service, subtype] and TM[service, subtype]. Parameter names (such as `eps.bus_voltage`) and command mnemonics (such as `MEM_LOAD`) are EOSAT-1 identifiers. Operations procedures are named by their card numbers in O1 (LEOP-001, COM-006, CTG-010). Random vibration levels are given in grms over 20–2000 Hz, sine levels in g, temperatures in degrees Celsius and temperature differences in kelvin. Times are UTC.

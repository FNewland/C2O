---
title: "Spacecraft Thermal Control — Design, Analysis and Test"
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

This is an open textbook on the thermal control of a small spacecraft: how to keep every unit on board inside its allowable temperature range, in every phase and mode of the mission, with nothing but radiation and conduction to move heat. It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and now want to do the work of a thermal engineer: set the thermal requirements, predict the orbital environment, build and solve a thermal mathematical model, choose and size coatings, insulation, radiators and heaters, set uncertainty and margins, plan and run thermal-balance and thermal-vacuum tests, correlate the model to the test, and hand the operations team the limits, heater logic and predictions it will fly with.

It is volume S2 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, takes a mission from need to a reviewed design and sizes its thermal control with a single node; this book starts where that one stops and goes to the network, the hardware, the test and the hand-over. Its last chapter delivers to volume O1, *Spacecraft Mission Operations*, which flies the spacecraft. Other volumes are referred to by number and title where their subject meets this one: D2 for systems engineering and verification, D3 for the space environment, S3 for power, S5 for propulsion, S6 for the onboard computer, P1 for optical payloads, V1 for assembly, integration and test.

**Part I — The problem and its physics (Chapters 1–6)** places thermal control in the spacecraft lifecycle and its requirements, then builds the physics a thermal engineer uses: the orbital thermal environment, surface properties and coatings, view factors and radiative exchange, conduction and contact conductance, and the thermal mathematical model that combines them.

**Part II — Thermal hardware (Chapters 7–10)** covers insulation, radiators and heat transport, heaters, thermostats and thermal control software, and the variable and storage devices a small spacecraft may need: phase-change capacitors, louvres, switches and coolers.

**Part III — Design cases, margins and a full study (Chapters 11–12)** builds hot, cold and survival cases, applies the uncertainty and margin chain, and follows one unit, the onboard computer, through an end-to-end study taken from the author's own analysis of the EOSAT-1 simulator.

**Part IV — Verification and operations (Chapters 13–15)** plans thermal-balance and thermal-vacuum testing, correlates the model to the test and to flight data, and derives the limits, planning rules and anomaly responses that operations needs.

**Part V — Reference** holds constants and property tables (Appendix A), the longer derivations with their numerical checks (Appendix B), the thermal software and its validation cases (Appendix C), the EOSAT-1 thermal model as configured (Appendix D), a glossary of ECSS terms with their NASA equivalents (Appendix E) and the register of design-review findings (Appendix F).

Every chapter opens with learning outcomes and closes with a summary and problems whose numerical answers follow them. Most problems need a calculator or a few lines of Python; some ask you to run a case on the open simulator and compare it with your prediction.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg, flying a Sun-synchronous orbit at a mean altitude of 513 km and an inclination of 97.39°, with a local time of ascending node of about 10:00. Its β angle stays between −20.8° and −31.2° all year, so the Sun always lies on its −Y side and its +Y face never sees it, and every orbit has an eclipse of 33 to 35 minutes. Body-mounted cells cover five faces and two Sun-tracking deployable wings carry more; the nadir face is the radiator of an ocean-colour imager whose detector is cooled to −15 °C and which sits on low-conductance mounts as a thermal island. Three heaters (battery, onboard computer, thruster catalyst bed) work under software thermostats. There is no external insulation.

EOSAT-1 flies on an open-source simulator written by the author, with a 16-node thermal network driven by the real attitude, eclipse, Earth view factors and electrical loads. This book analyses that network as configured, adds what a thermal engineer adds around a model (allowable temperatures, uncertainty and margin policy, end-of-life properties, design environments, sensors and a test campaign, recorded as extensions X1–X7), and compares its predictions with simulator runs. Where the analysis exposes a problem in the configuration, the chapter presents it as a design-review finding with its options; Appendix F collects eighteen of them.

### Numbers and sources

Every computed number in the book is produced by a script in the volume's `analysis` folder and recorded, with its inputs and an independent check (a limiting case, a second method, a dimensional check or a published benchmark), in the number log. Values read directly from the simulator configuration are cited by file (for example `tcs.yaml` or `mcs/limits.yaml`); values measured on simulator runs are marked [Sim]; assumptions are stated where they are used. References are cited in brackets by key, such as [GEVS] or [ECSS-E-ST-31C], and listed in the volume's source list; every one was checked against its source, and most are free to read.

### Conventions

The book uses SI units and British spelling. Temperatures are given in °C where a reader would read them on a console and in K inside equations. ECSS terms are used throughout, with the NASA (GEVS) equivalent given once where it differs; the glossary lists both. EOSAT-1 parameter identifiers (such as 0x0406 for the onboard computer's temperature) and configuration keys are the simulator's own.

# Using This Book with the C2O Tools

C2O is the open-source code base that holds the EOSAT-1 simulator, the SpaceCDF design tool of volume D1 and the series' engineering tools. Three parts of it matter here.

**The analysis scripts.** Each chapter's numbers come from scripts named after it (`ch02_eclipse_models.py`, `ch13_test_levels.py` and so on) in the volume's `analysis` folder, each writing a JSON file of results that the figure scripts in `figures/scripts` read. They need Python 3 with NumPy, SciPy, PyYAML and Matplotlib. They read the EOSAT-1 configuration directly, so a change to the configuration propagates to the book's numbers when the scripts are rerun. Two of them are complete thermal network solvers: `ch06_network.py`, the book's reference implementation (Chapter 6), and `ch13_netlib.py`, a second, compact implementation used for testing, correlation and operations (Chapters 13–15). The two agree with each other and with the simulator's own solver to within the tolerances given in Appendix C.

**The tools.** The series' engineering tools are small MIT-licensed Python packages in `tools/`. The shared core, `tools/c2o_core`, provides constants with their sources, a read-only EOSAT-1 configuration reader, orbit geometry and the series figure style, and several chapters use it. Two thermal tools are planned for this volume: `tools/thermnet`, a network solver with orbit heat loads, heater sizing and test-model correlation, and `tools/viewfactor`, for configuration factors and radiative couplings. They do not exist yet. Appendix C records the validation cases they will have to pass, with the results the book's scripts already obtain.

**The simulator.** The simulator in `sim/` flies EOSAT-1 with the same network the book analyses and publishes the temperatures an operator would see: the six panels, the onboard computer, the battery, the focal plane and the catalyst bed, with the heater states and duty cycles. Many problems ask you to set up a case there (a load shed in the cold season, a stuck heater, an imaging block in the hot season), predict the result with a script, and compare. Where the book finds a limitation of the simulator's model, such as the missing exchange between the wings and the body, it quantifies the effect and records it as a finding; the simulator itself is left as configured for this edition.

---
title: "Product Assurance and Reliability — An Open Textbook on Dependability, Safety and Quality for Small Spacecraft"
authors: "Franz Newland"
version: "OER edition 1.0 — 2027"
licence: "CC BY 4.0"
language: en
toc: true
---

# Product Assurance and Reliability

*An Open Textbook on Dependability, Safety and Quality for Small Spacecraft*

Franz Newland

Volume D4 of the open space book series

OER edition 1.0, 2027. Licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# Preface

### Who this book is for

This is an open textbook on the work of the product assurance (PA) and dependability engineer on a small spacecraft: setting up PA for a project, predicting and analysing reliability, running failure modes and effects analyses and fault trees, writing the safety case for launch, selecting, derating and radiation-qualifying electronic parts, controlling materials, processes and workmanship, assuring flight software and its configuration data, and running the nonconformance and critical-item systems that keep a flight build honest. It is written for final-year undergraduates, graduate students and early-career engineers, and for student CubeSat teams who have to do PA work on a real project or a capstone mission.

It is volume D4 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, introduces FMECA, single-point failures and series–parallel reliability in one chapter of a concept study. Volume D2, *Space Systems Engineering*, runs the project around them: requirements, reviews, risk and tailoring. Volume O1, *Spacecraft Mission Operations*, takes over the spacecraft after launch, with the anomaly reports and review boards that continue the work of this book in orbit. This book assumes the reader knows D1's material and refers to the other volumes by number and title where a topic belongs to them.

### The argument of the book

The book carries one quantitative argument from the first chapter to the last. A standard reliability prediction for EOSAT-1, the book's flight example, gives a probability of about 0.93 of surviving its first year and 0.83 of reaching its three-year design life. The open record of launched CubeSats shows roughly one in four surviving a year after a successful launch, and the census of small satellites launched from 2009 to 2016 finds more than four in ten failing in whole or in part. The prediction answers a narrower question, about random failures of units in a working spacecraft. Most CubeSats that fail do so early, from defects present at launch: a connector not mated, a harness short, a configuration error between the radio, the power system and the processor, a protection that cannot tell "not yet started" from "failed".

Most of the book is about closing that gap with the tools PA actually has: analyses that change the design while it can still change (Chapters 3 to 8), part, material and process discipline (Chapters 9 to 13), assurance of the software and the on-board tables that set most of a small spacecraft's fault protection (Chapter 14), records that let a team learn (Chapter 15), and a tailoring of the whole that spends a small team's effort where the evidence says it matters (Chapter 16). Chapter 16 puts a number on the trade: on EOSAT-1, the next unit of effort buys more reliability as powered system functional test than as further redundancy.

### What the reader does in this book

Each chapter teaches a method, derives the equations a practising engineer uses, works at least one example on EOSAT-1 from its configuration files, shows how the result is verified, and ends with problems. The reader builds EOSAT-1's mission-success block diagram and its FMECA, finds the hidden single-point failures in its switchover paths with a fault tree, plans its demonstration and functional tests, audits its inhibits for launch, checks its parts list against a parts policy and its bus against derating rules, brackets its radiation dose, screens its materials for outgassing, sizes its harness, assigns software criticality categories to its fault-protection tables, writes nonconformance reports from its own configuration history, and tailors the ECSS product assurance standards to a 6U mission.

### How the book is organised

**Part I — Product assurance in a space project (Chapter 1)** sets out what PA is for, the ECSS-Q branch and its NASA equivalents, how PA is organised and kept independent on a small team, and EOSAT-1's PA plan outline.

**Part II — Dependability (Chapters 2–7)** covers the reliability functions and distributions; reliability block diagrams, k-of-n and cold-standby redundancy, coverage and common cause; reliability prediction, allocation and its limits against the field record; failure modes, effects and criticality analysis with the hardware–software interaction analysis; fault tree analysis; and life testing, Weibull analysis, demonstration tests and functional test time.

**Part III — Safety (Chapter 8)** covers hazard analysis, inhibits and fault tolerance, batteries, pressure vessels and the safety data package for launch.

**Part IV — Parts, materials, processes and software (Chapters 9–14)** covers EEE parts selection, grades and commercial parts; derating, part stress and worst-case analysis; radiation hardness assurance; materials, mechanical parts and processes; workmanship in soldering, crimping and harness manufacture; and software product assurance.

**Part V — Control, records and tailoring (Chapters 15–16)** covers nonconformances, alerts, critical items, lessons learned and the end item data package, and the tailoring of product assurance for CubeSats from the evidence.

**Appendices** hold the reliability mathematics reference with generated tables (A), EOSAT-1's FMECA and critical-item list (B), the validation cases for the dependability calculations (C), PA document templates (D), a glossary with acronyms (E), and the register of the design-review findings raised in this book (F).

Every chapter opens with recommended background and learning objectives and closes with a summary, problems with numerical answers where a problem has one, and references.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg and a wet mass of 12.378 kg, flying a Sun-synchronous orbit at 513 km and 97.39° inclination. It carries a cooled wide-field pushbroom imager for ocean colour, an NPT30-I2-class iodine gridded-ion thruster (which replaced a green-monopropellant module on 4 December 2026), deployable solar wings on a drive, a 100 Wh lithium-ion battery on an unregulated bus of 24.0 to 33.6 V, an S-band transponder pair with burn-wire-released patch antennas, a UHF beacon, four reaction wheels in a pyramid, and an on-board computer pair. Its design life is three years. It is flown on the author's open-source simulator and mission control system, whose configuration files describe the spacecraft as built: subsystem parameters, power lines and protection levels, fault-detection rules, event-action tables, on-board control procedures and the flight manual.

The configuration describes a spacecraft with deliberate redundancy and deliberate single strings, which is what a PA book needs. Cold-redundant OBCs, transponders and power distribution paths, a 3-of-4 wheel set and hot-redundant star cameras sit beside a single magnetometer, a single gyro unit and a single imager chain. The configuration files also record their own defect history in comments, with dates and rulings: a battery heater thermostat that could never fire, a fault rule that latched safe mode on the first tick of every run, event-action rules routed to the wrong function. Chapters 14 and 15 turn that history into software problem reports and nonconformance reports.

The simulator holds no reliability requirement, no failure rates, no parts policy, no hardware inhibit chain and no software criticality categories, because a flying spacecraft does not need them. A book about product assurance does, and this one adds them as stated extensions, each marked [EXTENSION] where it is first used and argued in the volume's extension register: a reliability requirement of 0.80 at three years by prediction, planning failure rates and a dormant ratio for cold spares, switching coverage and common-cause ranges, a parts policy, software categories, a pressurant for the former module kept as a worked example, a hardware inhibit chain (the series chain of three separation switches, one in the return), and a shielding value for radiation analysis (the series baseline of 2.5 mm aluminium-equivalent, with sensitivity at 1 and 4 mm). The series-wide decisions shared with other volumes, such as the protoflight model philosophy and the processor class, follow the editor's baseline register.

### Design-review findings

Where the analysis in a chapter exposes a problem in EOSAT-1's baseline (a redundancy whose switchover needs the function it replaces, a protection set where it cannot act, a beacon with no inhibit behind its separation switches, a reliability requirement that misses the dominant failure mechanism), the book leaves the configuration as it is and presents the problem as a design-review finding, with the analysis behind it, the options and a recommendation. The findings, nineteen at the revision of 15 December 2026, are collected in Appendix F for the author's rulings in a later edition.

### Numbers and sources

Every computed number in the text comes from a script in the volume's `analysis/` folder, which reads the frozen EOSAT-1 configuration and the volume's extensions, prints its results and checks each by an independent route (a limiting case, a second method, a dimensional check or a published benchmark). The number logs record each value with its inputs, its script and its check, so that a reader can rerun any calculation and a later edition can update them all together. Where a chapter needs a value from another chapter, its script imports the other chapter's script, so that the two cannot drift apart.

The book leads with ECSS terminology and gives the NASA equivalent once. Sources are open wherever possible: ECSS standards and training material (free after registration), NASA standards, technical reports and handbooks, the CubeSat Design Specification, the NASA Small Satellite Reliability Initiative, open-access conference papers and journal articles, and the public investigation report on the loss of Hitomi. Each reference was checked against its source. Closed standards and books appear only as further reading, and no content is drawn from them.

### Conventions

The book uses SI units and British/Canadian spelling. Failure rates are in FIT (failures in $10^9$ hours) and the design life is 26 298 hours (3.0 years of 365.25 days). Severity categories, criticality numbers and software categories follow the ECSS-Q standards. Configuration keys are printed in a monospace face with the file they come from, for example `simulation.yaml: eps.bus_protection.eps_safe_v`. Design-review findings carry identifiers of the form D4-DR-nn; extensions X1 to X9 refer to the volume's extension register.

# Using This Book with the C2O Tools

The worked examples of this book can be reproduced with open software that runs on a laptop. The tools involved are at different stages of readiness, and this note says which is which.

### The EOSAT-1 simulator and its configuration (ready)

The simulator repository provides the data most chapters work from and some of the tools.

- The configuration in `sim/configs/eosat1/` supplies the power lines and protection levels (`eps.yaml`, `simulation.yaml`), the fault-detection rules (`subsystems/fdir.yaml`), the on-board monitoring and event-action tables (`monitoring/`), the fault-propagation model and safing procedures (`fdir/`), the on-board control procedures (`obcp/`) and the flight manual (`manual/`). Chapters 5, 6, 8, 10, 13, 14 and 15 read them directly.
- `sim/tools/power_budget.py` sweeps the solar beta angle over a year and reports generation, load and margin for each operating profile at end of life. Chapter 3 runs it with one solar wing to test the 1-of-2 wing assumption.
- The simulator's failure catalogue and scenario engine can inject the failures of the FMECA and score the response, which makes them a validation facility for the fault-protection tables (Chapters 5 and 14).
- The configuration's own consistency tests, which check that copies of the bus-voltage protection levels equal their single source and that event-action rules match their descriptions, are treated in Chapter 14 as software PA controls.

### SpaceCDF (ready, Phase 0 to B)

SpaceCDF, the open concurrent-design tool of D1, holds the C2O planning failure-rate table (`design/configs/reliability_rates.yaml`) that this book uses as extension X2, a reliability model with the same block conventions as Chapter 3, and an FMECA library and closure tracker. Chapter 4 shows where its parametric shortcut departs from a block-level model, and Chapter 5 where its risk-priority scoring departs from the ECSS criticality number.

### The series dependability tool (built)

The series tool map gives this volume a dependability package, `tools/dependability` (T13): an ECSS FMECA worksheet with critical-item and single-point-failure lists, reliability block diagrams and fault trees, parts count and derating checks. It now exists in the repository with source, tests and a validation file, and was built after the chapters were drafted. The chapters therefore still compute their numbers with the scripts in the volume's `analysis/` folder, and Appendix C fixes the 20 validation cases (closed forms, published benchmarks and second implementations) that those scripts pass and that were set for the tool; the tool's `VALIDATION.md` records the cases it reproduces. The figures use the series plotting style from the shared core package `tools/c2o_core`.

### Running the scripts

The analysis scripts need Python 3.11 or later with NumPy, SciPy, Matplotlib and PyYAML. Each script prints its results and its checks; run them from the volume folder, for example `python3 analysis/ch13_harness.py`, and add `--json` for machine-readable output. The figure scripts in `figures/scripts/` import the analysis scripts and write the figures to `figures/out/`. `python3 analysis/chC_validation.py` runs the validation cases of Appendix C.

---
title: "Space Systems Engineering Through the Lifecycle — An Open Textbook on Running a Spacecraft Project from Requirements to Disposal"
authors: "Franz Newland"
version: "OER edition 1.0 — 2027"
licence: "CC BY 4.0"
language: en
toc: true
---

# Space Systems Engineering Through the Lifecycle

*An Open Textbook on Running a Spacecraft Project from Requirements to Disposal*

Franz Newland

Volume D2 of the open space book series

OER edition 1.0, 2027. Licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0).

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# Preface

### Who this book is for

This is an open textbook on the systems engineering of a spacecraft project after its feasibility study: how a team keeps a spacecraft's technical baseline coherent from the system requirements review through preliminary and detailed design, qualification, acceptance, launch, commissioning, operations and disposal, and how it decides at each review whether to go on. It is written for final-year undergraduates, for graduate students in systems engineering, for early-career engineers joining a space project, and for student CubeSat teams who have finished a Phase A study and now have to run the project.

It is volume D2 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, takes a mission from a stated need to a reviewed concept: the Phase 0/A study, a requirement set at system requirements review level, a first N² matrix, Phase A budgets with margins, a risk register, a parametric cost estimate and the definitions of the review gates. Volume O1, *Spacecraft Mission Operations*, starts where the operations team takes over the spacecraft. This book covers the systems engineering between and around them. It assumes the reader knows D1's material and refers back to it by chapter instead of repeating it.

### What the reader does in this book

Each chapter carries one spacecraft, EOSAT-1, through one part of the lifecycle and asks the reader to do the work a systems engineer does there: allocate and trace requirements, tailor standards, model the system, write interface control documents, run changes through a board, keep budgets with margins, define and justify the design, prepare and hold reviews, manage risk, cost and schedule, judge readiness, plan and close verification, hand the spacecraft to operations, keep control of change in orbit, and close the project out. The book's running thread is a dated project history: each chapter opens at a point on EOSAT-1's schedule, from the kick-off of Phase B in January 2024, through launch on 20 August 2026, to the end-of-life review in August 2028 and the mission close-out after disposal.

The reader keeps EOSAT-1's baseline the way a modern team would: requirements, budgets and configuration as plain files under version control, with scripts that check them on every change. The open modelling tools of Chapter 4 (the SysML v2 pilot implementation and Eclipse Capella), the simulator's own analysis tools and the volume's analysis scripts support that work; the series' systems engineering tools are specified in the appendices.

### How the book is organised

**Part I — The lifecycle and its rules (Chapters 1–4)** maps the ECSS project phases and reviews onto NASA's life cycle and ISO 15288's processes; carries requirements from the system requirements review to the allocated baseline with traceability to evidence; sets out the standards a space project lives under and how to tailor them; and builds EOSAT-1's system model with open tools.

**Part II — Controlling the technical baseline (Chapters 5–8)** covers interface management and interface control documents, configuration management and change control, technical budgets and margins through the lifecycle, and design definition, justification and technical performance measurement.

**Part III — Decisions, risk, cost and readiness (Chapters 9–13)** covers technical reviews from SRR to end of life; risk management through the lifecycle; cost, schedule and earned value; technology, manufacturing and integration readiness; and verification planning and close-out.

**Part IV — Into orbit and out again; practice (Chapters 14–17)** covers the transition to operations, in-orbit systems engineering and the end of life; tailoring systems engineering for CubeSats and university teams; lessons from documented failures; and the systems engineering of a platform that is built more than once.

**Appendices** hold the EOSAT-1 systems engineering data pack (A), the guides and validation cases for the series' systems engineering tools (B, C and D), a cross-reference of ECSS and NASA review criteria (E), a bilingual glossary with acronyms (F), and the register of the design-review findings raised in this book (G).

Every chapter opens with recommended background and learning objectives and closes with a summary, problems with numerical answers where the problem has one, and references.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg and a wet mass of 12.378 kg, flying a Sun-synchronous orbit at 513 km and 97.39° with a local time of ascending node of about 10:00. It carries a cooled wide-field pushbroom imager for ocean colour in four bands, an NPT30-I2-class iodine gridded-ion thruster (which replaced a 1U green-monopropellant module in December 2026; Chapter 6 treats the change as ECR-006), deployable solar wings on a drive, a cold-redundant on-board computer, an S-band transponder with a three-rung data-rate ladder and a UHF beacon. It is flown on the author's open-source simulator and mission control system, and every EOSAT-1 value in this book comes from that simulator's configuration or is computed from it.

The simulator describes the spacecraft as built and flown. It holds no requirement baseline, no margin history, no cost, schedule, risk or configuration records, because a flying spacecraft does not need them. A book about systems engineering does, and this one adds them as stated extensions, each marked [EXTENSION] where it is first used and argued in the volume's extension register: the requirement baseline, the maturity categories of the mass budget, the technology readiness of each unit, the cost baseline, the review schedule, the risk register, the configuration history and an earned-value status. Where a value is a teaching assumption, the text says so.

The configuration's real history supplies the project's engineering changes. The files record, with their dates and rulings, the orbit moving from 450 km to the 513 km of the tracked spacecraft, the reversal of a "no deorbit capability" ruling that added a 34.3 m/s disposal burn, the rebalancing of the on-board computer's power line, the restoration of the focal-plane cooler line after one file drifted from two others, and the re-ruling of the imager's geometry. This book places those changes inside a back-dated project schedule and treats them as change requests.

### Design-review findings

Where the analysis in a chapter exposes a problem in EOSAT-1's baseline (a margin that does not close under one policy, a requirement verified against itself while its parent is not, a command that changes on-board parameters without the protection given to other hazardous commands), the book leaves the configuration as it is and presents the problem as a design-review finding, with the analysis behind it and the options open to the project, gives it an identifier of the form D2-DR-nn, and collects every finding in the register of Appendix G. Findings that belong to another volume of the series (the launch mass against the dispenser, the drag area, thermal limits, the S-band flux density, the first transmission after deployment) are cited with their owner. Readers should treat the findings as worked material: each one is the kind of discovery a systems engineer is paid to make, and each one has more than one defensible answer.

### Numbers and sources

Every computed number in the text comes from a script in the volume's `analysis/` folder, which reads the frozen EOSAT-1 configuration and the volume's extensions, prints its results and checks each by an independent route (a limiting case, a second method, a dimensional check or a published benchmark). The number logs record each value with its inputs, its script and its check, so that a reader can rerun any calculation and a later edition can update them together. Every figure that is a plot or a schematic is drawn by its own script.

The book leads with ECSS terminology and gives the NASA equivalent once. Sources are open wherever possible: ECSS standards (free after registration), NASA procedural requirements, handbooks and technical reports, GAO best-practice guides, the CubeSat Design Specification, open-access conference papers and the public investigation reports on mission failures. Each reference was checked against its source. Closed standards and books appear as further reading only, and nothing is drawn from them.

### Conventions

The book uses SI units and British/Canadian spelling. Costs are in thousands of Canadian dollars (kCAD) on D1's 2025 basis. Requirement identifiers (MR-, SR-, IR-, OR-), interface identifiers, risk identifiers (R-nn) and extension identifiers (X-nn) are EOSAT-1 identifiers used throughout the volume. Configuration keys are printed in a monospace face with the file they come from, for example `prop.yaml propellant_mass_kg`. Dates are ISO 8601; times are UTC.

# Using This Book with the C2O Tools

The worked examples of this book can be reproduced with open software that runs on a laptop. Four groups of tools are involved, and this note says what each one is.

### The EOSAT-1 simulator tools (ready)

The simulator repository includes analysis tools that verify the flying configuration, and the book uses them as they are.

- `sim/tools/power_budget.py` sweeps the solar beta angle over a year, ticks the production power and thermal models at the end-of-life sizing case and reports generation, load and margin for each operating profile. Its exit status is non-zero when the nominal margin ratio falls below 1.10 or the load-shed protection trips, so it can run as a continuous-integration check. Chapters 7 and 13 use it.
- `sim/tools/link_budget_ladder.py` computes the link margin for each rung of the data-rate ladder and each ground station. Chapters 5, 7 and 13 use its results.
- `sim/tools/procedure_audit.py` checks every telecommand and telemetry reference on every operations card against the command catalogue, the parameter database and the housekeeping structures. Chapters 13 and 14 use it as verification of the operations requirements.
- The configuration's consistency tests check that the subsystem files agree with each other; Chapter 6 treats them as configuration control.

### SpaceCDF (ready, Phase 0 to B)

SpaceCDF, the open concurrent-design tool of D1, covers the concept and preliminary phases: requirement trees with quality checks, budget allocation, interfaces and ICD issues, change proposals and snapshots, margin policies, gate profiles and exports to Eclipse Capella, textual SysML v2, ReqIF and ECSS-E-TM-10-25. Chapters 2, 4, 5, 6 and 9 show where it fits.

### The series systems engineering tools (built)

The C2O tool map gives this volume two small packages for the systems engineering of Phases B to F. Both exist in the repository's `tools/` folder with source, tests and a validation file: `tools/se_trace` (requirements, traceability, configuration traces, margin tracking, the verification control document and the test matrix) and `tools/review_pack` (review data packs, including earned value). They were built after the chapters were drafted. The chapters therefore still compute their numbers with the scripts in the volume's `analysis/` folder, which implement the subset each chapter needs, and Appendices B, C and D specify inputs, checks and validation cases as they were proposed before the build. A reader who runs the tools should take the command names and file formats from each tool's `README.md` and `VALIDATION.md`, which govern where they differ from the appendices. Where a chapter says that a check "runs in CI", the check exists as a script in the volume's sources; wiring it into a project's own continuous integration is left to the reader.

### Open modelling tools (ready, external)

Chapter 4 works with the SysML v2 pilot implementation and its Jupyter kernel, and with Eclipse Capella, both open source and used as they are. EOSAT-1's SysML v2 model is printed in the chapter as a textual listing, and a script checks its mass and power roll-ups against the configuration; in this edition the listing was not run through the pilot implementation's kernel, and doing so is the chapter's first problem. The Capella part of the chapter describes the project that SpaceCDF's exporter generates.

### Running the scripts

The analysis scripts need Python 3.11 or later with NumPy, SciPy, Matplotlib and PyYAML. Each script prints its results and its checks; run from the volume's `analysis/` folder, for example `python3 ch14_operations_eol.py`. The figure scripts in `figures/scripts/` read the scripts' JSON output and write the figures to `figures/out/`.

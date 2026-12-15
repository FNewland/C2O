---
title: "Spacecraft Power Systems — An Open Textbook on the Electrical Power System of a Small Spacecraft"
authors: "Franz Newland"
version: "OER edition 1.0 (draft for the author's review) — 2027"
licence: "CC BY 4.0"
language: en
toc: true
---

## Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on the electrical power system (EPS) of a small spacecraft: how to design it, analyse it, build and test it, and hand it over to the people who will fly it. It is written for final-year undergraduates, graduate students and early-career engineers who know the basics of spacecraft design and now want to do the work of one discipline, and for engineers from other subsystems who need to understand what the power system can and cannot do for them.

It is volume S3 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, sizes an array and a battery in a few steps as part of a whole-spacecraft design; this book derives each of those steps, adds the ones a concept study leaves out, and checks every result against an independent calculation. Volume O1, *Spacecraft Mission Operations*, flies the power system from the console; this book explains where each of its power limits and cards comes from. Other volumes own the neighbouring disciplines and are referred to by number and title: D3, *Space Environment*, for the radiation environment; D4, *Product Assurance and Reliability*, for FMECA and derating; S2, *Spacecraft Thermal Control*, for array and battery temperatures; S4, *Attitude Determination and Control*, for pointing and the solar-array drive as an actuator; S7, *Flight Software*, for the FDIR that implements the protection logic; V1, *Assembly, Integration and Test*, for the test facilities; V2, *Launch Interfaces and Procurement*, for launch-safety rules; and L2, *Space Sustainability*, for passivation.

The book follows the structure of the European standard for spacecraft electrical engineering, ECSS-E-ST-20C Rev.2, and gives the NASA equivalent once where it differs.

**Foundations (Chapters 1–2)** set out what the EPS must do, how the standards organise the work, how mission needs become verifiable requirements, why power systems fail, and how the Sun, the orbit and the attitude set the power available.

**Generation (Chapters 3–5)** covers solar cells from the junction to the datasheet, the radiation and environmental degradation of arrays, and the electrical and mechanical design and sizing of an array.

**Storage (Chapters 6–7)** covers lithium-ion cells, their models and their ageing, and the design, sizing and safety of a battery.

**Conditioning, distribution and protection (Chapters 8–10)** compare direct energy transfer with maximum power point tracking and the bus types, analyse converters and charge control, and design the distribution, protection, grounding and electromagnetic compatibility of the power system.

**The system (Chapters 11–13)** brings the parts together: fault management and the protection ladder, energy balance and power budgets through the mission, and the modelling and simulation of the power system, including how far the simulator can be trusted.

**Verification and operations (Chapters 14–15)** plan the analysis, inspection and test that accept the power system, and the hand-over to operations: commissioning, trending, planning constraints and end-of-life passivation.

**Appendices** collect the derivations with their numerical checks (A), the EOSAT-1 EPS data sheet (B), the validation cases of the planned power tool (C), a glossary and list of symbols (D), and the register of design-review findings (E).

Chapters 1 and 2 are for every reader. Chapters 3–5, 6–7 and 8–10 can then be read in any order. Chapters 11–13 assume the earlier chapters, and Chapters 14–15 assume Chapters 11–13. Every chapter opens with a short paragraph, its recommended background and a list of learning objectives, and closes with a summary, problems with numerical answers and references. Most problems need a calculator, a spreadsheet or a short script; some ask you to run the open simulator or the volume's analysis scripts.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is the 6U Earth-observation CubeSat of the series: 12.0 kg dry, 12.378 kg wet, in a Sun-synchronous orbit at a mean altitude of 513 km and an inclination of 97.39°, with a local time of ascending node of about 10:00 and an ocean-colour imager. It completes an orbit every 94.5 minutes, and its β angle stays between −20.6° and −30.7° all year, so it never has an eclipse-free season.

Its power system has five body-mounted panels and two deployable wings of triple-junction gallium-arsenide cells, 0.438 m² of cells in all, with the wings turned to follow the Sun by a single-axis drive about the orbit normal. A maximum power point tracker (a series buck converter in Chapter 8's proposal) feeds an unregulated bus clamped by a GomSpace NanoPower BPX battery of eight 18650 lithium-ion cells in series, 100 Wh, 24.0 to 33.6 V. A cold-redundant power distribution module switches and protects nine lines, and a voltage ladder sheds loads in a fixed order as the bus falls. At three-year end of life and the worst β, the array delivers 45.7 W on orbit average against a nominal load of 22.9 W; the battery's deepest regular discharge is 13.3 % of its capacity in the longest eclipse.

EOSAT-1 is flown on the author's open-source simulator and mission control system. Its EPS model is one of the book's subjects: each chapter compares the simulator with an independent calculation, and Chapter 13 takes the model apart. EOSat-3U, the 3U spacecraft of *Concurrent Spacecraft Design*, appears once, as a benchmark for the sizing chain the two volumes share.

### Numbers

Every EOSAT-1 number in this book comes from the simulator configuration in `sim/configs/eosat1/`, frozen for this edition, or is computed from it by a script in the volume's `analysis/` folder. The headline numbers are recorded in `NUMBERS.md` (H-numbers) and each chapter's numbers in `analysis/NUMBERS_chNN.md` (N-numbers), with the script that produces each value, its inputs, and an independent check: a limiting case, a second method, a dimensional check or a published benchmark. The text and the scripts agree; a reader who reruns the scripts gets the numbers printed here.

Values that EOSAT-1's configuration does not define, such as the cell type, the string layout or the battery's equivalent-circuit parameters, are defined once in `EOSAT1_EXTENSIONS.md` and marked [EXTENSION] where first used. Inputs that rest on judgement are labelled as assumptions in the text and as `[ASSUMPTION]` in the number logs, so a reader can see which results would change when a datasheet or a measurement arrives. Chapter 14, Table 14.1, lists the test that will close each.

### Design-review findings

The analyses were run on EOSAT-1 as configured, without changing the configuration. Where an analysis exposed a problem in the baseline, the chapter presents it as a design-review finding with its evidence, its options and a recommendation, and keeps using the configured value until the author rules. Appendix E lists all of them, S3-DR-01 to S3-DR-30. The chapters cite each by its register number, and other volumes cite them in the same form. Some are design changes to the spacecraft, some are corrections to the simulator or its manual, and some are corrections to operations cards; reading the register is a fast way to see what a power-system review of a real CubeSat turns up. Three of them (S3-DR-28 to S3-DR-30) come from reading bought units' datasheets and the launch specifications against the baseline, and are taught as found, with no design change proposed.

### Conventions

The book uses SI units and British/Canadian spelling, ECSS terminology with NASA equivalents given once, and the ECSS verification methods: test, analysis, review of design and inspection. Telemetry parameters are written with their EOSAT-1 names and identifiers (for example `eps.bus_voltage`, 0x0105) and telecommands with their mnemonics (for example `EPS_POWER_ON`); both are printed in a fixed-width face and are not translated. Battery current is positive on charge in the models of Chapters 9, 13 and 15. The β angle is negative when the Sun is on the −Y side of EOSAT-1's orbit plane, as it is all year. Beginning of life (BOL) and end of life (EOL) refer to the three-year design life unless stated. References are cited as [Key], matching the volume's `SOURCES.md`, in which every reference was checked against its source.

# Using This Book with the C2O Tools

The book is written to be worked with software, and everything it uses is open.

**The simulator.** EOSAT-1's simulator and mission control system are in the repository's `sim/` folder under the GNU General Public License v3.0. The EPS model is `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py`; its configuration is `sim/configs/eosat1/subsystems/eps.yaml` with the protection levels in `simulation.yaml`. The budget tool `sim/tools/power_budget.py` ticks the production EPS and thermal models through a year-long β sweep and a set of operating profiles and reports orbit-average generation, load and margin; with `--min-margin-ratio 1.10` it fails if any profile's end-of-life margin is below that ratio. The book never modifies the simulator; its scripts import it read-only, and where a chapter needs a different configuration (no load shed, a failure injection) it changes an in-memory copy.

**The analysis scripts.** Every computed number is produced by a script in `analysis/`, named `chNN_<topic>.py`, using only the Python standard library, NumPy, SciPy, Matplotlib and PyYAML. Each writes its results to `analysis/out/` as JSON and a log, and its chapter's number log lists what it computes. Run them from the `analysis/` folder in chapter order, because later chapters read earlier outputs: `00_baseline_check.py` first, then the scripts of Chapters 2 to 12 in the order their number logs give, then `ch13_sim_runs.py` (which drives the simulator and writes the traces that Chapters 13 and 15 use), the remaining Chapter 13 to 15 scripts, and finally `A_derivations.py`, `B_datasheet.py` and `C_validation.py` for the appendices. Two scripts read open data that are downloaded once outside the repository: the NASA PCoE battery data set (Chapters 6 and 14, path given on the command line) and the transcribed tables of the open JPL radiation handbook (Chapter 4, stored in `analysis/data/`).

**The figures.** Every plot and schematic is drawn by its own script in `figures/scripts/`, writing a PNG at 200 dpi to `figures/out/`. A figure can be redrawn whenever its data change, and a reader who wants to know how a curve was computed can read its script.

**The planned power tool.** The series tool map (`tools/TOOL_MAP.md`) assigns this volume a C2O engineering tool, T7 `powerbal`, for array sizing, energy balance, battery cycling and end-of-life analysis, to be published under the MIT licence with YAML inputs, a command-line interface and tests that reproduce open benchmarks. It is not yet built. The analysis scripts are its reference implementations, and Appendix C lists its validation benchmarks with their status in this edition. When the tool exists, the worked examples will be rerun with it and the appendix will report its results.

**Problems that use the software.** Some problems ask you to inject a failure (a lost string, a stuck drive, a failed cell) into the simulator or its budget tool and compare the result with your own calculation. The comparison is the point: where the two disagree, Chapter 13 shows how to find out which one is wrong.

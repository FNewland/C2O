---
title: "Orbit Determination, Orbit Control and Propulsion — An Open Textbook for Small Spacecraft"
authors: "Franz Newland"
version: "OER edition 1.0, first draft, December 2026"
licence: "CC BY 4.0"
language: en
toc: true
---

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on the engineering of a small spacecraft's orbit: designing it, knowing where the spacecraft is on it, changing it, and leaving it at the end of the mission, together with the propulsion system that does the changing. It is written for final-year undergraduates, graduate students and early-career engineers who know the first estimates of spacecraft design (Keplerian elements, a Hohmann transfer, the rocket equation, a first-order lifetime) and now want to do the work of a flight dynamics team and a propulsion design review: perturbation theory and numerical propagation, orbit determination, manoeuvre design, Δv budgets with margins, collision avoidance, propulsion system design and test, and compliance with the disposal rules.

It is volume S5 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, makes the first orbit selection, lifetime estimate and propulsion trade that this book starts from, and volume O1, *Spacecraft Mission Operations*, flies the manoeuvres, conjunctions and disposal that this book designs. S5 is the engineering between them. Where another volume owns a subject, this book refers to it by number and title: D3, *Space Environment*, for the thermosphere and solar activity; S4, *Attitude Determination and Control*, for the burn attitude and the wheels; S7, *Flight Software*, for the arming and abort logic; V1, *Assembly, Integration and Test*, and V2, *Launch Interfaces and Procurement*, for the test campaign and the launch-safety interface; O3, *Space Situational Awareness Analysis*, for catalogue orbit determination and population-level collision risk; L1, *Space Law, Licensing and Export*, and L2, *Space Sustainability*, for the licence and the wider debris context.

**Part I, Orbits and their perturbations (Chapters 1–5)** sets out what the orbit engineer delivers through the project lifecycle and reads EOSAT-1's baseline from its configuration (Chapter 1); revisits two-body motion and defines the reference frames and time systems (Chapter 2); derives the perturbations and the Gauss equations and ranks the forces for EOSAT-1 (Chapter 3); designs Sun-synchronous, repeat-ground-track and frozen orbits for Earth observation (Chapter 4); and treats drag, solar activity and orbital lifetime (Chapter 5).

**Part II, Knowing where the spacecraft is (Chapters 6–8)** writes the measurement models for GNSS and ground tracking (Chapter 6), develops batch least squares and the Kalman filter with their consistency tests (Chapter 7), and explains SGP4, the TLE and the CCSDS orbit messages that carry an orbit between organisations (Chapter 8).

**Part III, Moving the spacecraft (Chapters 9–11)** designs impulsive, finite and low-thrust manoeuvres and their error budgets (Chapter 9), builds and stress-tests a Δv budget and station-keeping strategy (Chapter 10), and computes the probability of collision and the avoidance manoeuvre that reduces it (Chapter 11).

**Part IV, Propulsion (Chapters 12–14)** derives the thrust and rocket equations and the nozzle theory behind specific impulse (Chapter 12), designs chemical feed systems and the interfaces of a monopropellant module, with EOSAT-1's former module as the worked design and the controlled-goods reason it was given up (Chapter 13), and treats electric propulsion and EOSAT-1's iodine gridded-ion thruster (Chapter 14).

**Part V, End of life, verification and safety (Chapters 15–16)** applies the disposal rules and designs EOSAT-1's disposal and a drag-sail alternative (Chapter 15), and verifies the propulsion system, its pressure levels, inhibits and flight software, and hands it over to operations (Chapter 16).

**Appendices** collect the constants and notation (A), the derivations the chapters use (B), the validation cases for the volume's tools (C), EOSAT-1's flight dynamics and propulsion data sheet (D), a glossary (E) and the register of design-review findings (F).

Every chapter opens with a short paragraph and its learning outcomes, works at least one numerical example on EOSAT-1 with inputs, method, result and a sanity check, says how its results would be verified, and closes with a summary, problems with numerical answers, and references. Most problems need a calculator or a few lines of Python; some ask you to run a script from the book's sources.

### The flight example: EOSAT-1

One spacecraft carries the book, as it carries every volume of the series. EOSAT-1 is a 6U Earth-observation CubeSat with an ocean-colour imager, a dry mass allocation of 12.0 kg and a wet mass of 12.378 kg, flying a Sun-synchronous orbit at 513 km and 97.39° with a local time of ascending node of about 10:00. Its orbit is defined by a two-line element set with an epoch of 20 August 2026. It carries a zenith-pointing GPS receiver, an S-band transponder that five high-latitude ground stations can range to, and, since December 2026, a 1U iodine gridded-ion thruster of the NPT30-I2 class on the −X face: 0.378 kg of solid iodine, 0.80 mN for 60 W at a design specific impulse of 1165 s, for 354 m/s of capability against 65.8 m/s required for a two-year mission and its disposal flown as 20-minute arcs. Until then it carried a 0.33 N LMP-103S monopropellant blowdown module, which Chapters 9 to 16 keep as a worked comparison; Chapter 13 explains why it was replaced.

EOSAT-1 is flown on an open-source simulator and mission control system written by the author. Its configuration files, under `sim/configs/eosat1/`, are the authority for every EOSAT-1 value in the book, together with the series baseline (`books/kit/EOSAT1_SERIES_BASELINE.md`) that settles values several volumes share. Where the book needs a value the configuration does not define, such as the GNSS receiver class, the ranging accuracy, the orbit-determination requirement or the thruster's minimum on-time, it defines it once as an extension, marked `[EXTENSION Xn]` where it is first used and listed in `EOSAT1_EXTENSIONS.md`.

The book teaches with EOSAT-1 as configured. Where the analysis shows a problem in the baseline (a margin that does not close, a requirement that is not met, a procedure that cannot be flown), the chapter presents it as a design-review finding, with the analysis, the consequence and the options, and leaves the configuration unchanged for the author and the owners to decide. Twenty findings arise in this edition, from the altitude at which the design density is quoted (Chapter 1) to the count of propulsion inhibits (Chapter 16); four of them were closed by the change of propulsion and stay in the text as worked findings. Appendix F collects them. Three of them concern the drag model and four the disposal, and a reader who wants to see how analysis feeds a design review can read the register first and follow its references.

### Numbers

Every computed number in the book is produced by a script in the volume's `analysis/` folder, run against the frozen configuration, and recorded with its inputs and an independent check (a limiting case, a second method, a dimensional check or a published benchmark) in `NUMBERS.md` and the chapter files `analysis/NUMBERS_chNN.md`. The text and the scripts agree; a reader can rerun any script and should get the same number. Inputs that are assumed rather than calculated are marked `[ASSUMPTION: …]` in the number files and in plain words in the text. The book reproduces the configuration's own figures first (the 354 m/s capability, the 65.8 m/s requirement, the 5.0-year natural lifetime, the 34.3 m/s disposal flown as 459 arcs) and then tests them. The values of the former monopropellant module are held explicitly in `analysis/ch09_common.py`, so the chemical examples still run.

### Sources

Every reference was looked up and confirmed against its source, and the volume cites open material: ECSS and CCSDS standards, NASA and ESA reports and handbooks, open-access papers, regulators' published decisions and public datasheets. `SOURCES.md` records each with its URL, the date it was checked and what it supports. Closed textbooks appear only as further reading, and nothing is drawn from them. Datasheets are cited for the values they publish on the date checked; naming a product does not endorse it, and EOSAT-1's own thruster is deliberately described as a generic unit, because no catalogue thruster matches its configured numbers.

### Conventions

The book uses SI units, ECSS terminology with the NASA equivalent given once, and UK spelling as in D1 and O1. Altitudes need care, because three appear for EOSAT-1 (Chapter 1 and Appendix A): the configuration's 513 km, used with a spherical radius where the configuration used it; the TLE's semi-major axis; and the mean geodetic altitude above WGS 84. Times are UTC unless stated. Configuration keys, telemetry parameters and commands are EOSAT-1 identifiers, printed in a fixed-width face (`prop.yaml`, `0x0B15`, `PROP_ARM`), and are not translated.

# Using This Book with the C2O Tools

The book's computations live in three places, and a reader can use all three.

**The simulator.** EOSAT-1's simulator, in `sim/` and published under GPL-3.0, already implements much of what an orbit and propulsion engineer needs to see working: SGP4 propagation of the EOSAT-1 orbit with frame conversions and station contacts, firing arcs applied in segments by re-fitting the element set, a GPS receiver model, the iodine thruster with its reservoir, neutralisers, arming, interlocks and aborts, the manoeuvre activity in the planner, eclipse prediction, and a power budget with the arc profile. Chapters 6, 8, 9, 14 and 16 use these models directly, and say where the simulator's simplifications (no drag beyond SGP4's B*, white GPS noise, no discharge physics, no grid erosion over time, no plume deposition) stop it from showing what the chapter teaches. The simulator's propulsion guide (`sim/docs/PROPULSION_GUIDE.md`) and the training scenarios it lists let a reader fly an arc, a neutraliser failure or an iodine loss and watch the interlocks and aborts of Chapters 9 and 16 at work.

**The analysis scripts.** Every number and figure comes from a short Python script in `analysis/` or `figures/scripts/`, using only the standard library, numpy, scipy, matplotlib, PyYAML and sgp4, with pymsis optional for the NRLMSIS density checks. Run a script with `python3 -I analysis/<script>.py` from the volume folder; it prints its results, and most scripts also write them to a JSON or NumPy file beside them, which the figure scripts read. The scripts read the EOSAT-1 configuration directly, so a change to the configuration changes the numbers. Chapter 16's verification matrix, for example, is generated from `prop.yaml` row by row.

**The C2O engineering tools.** The series' engineering tools are small MIT-licensed Python packages in `tools/`, each with a command-line interface, YAML inputs and tests that reproduce open benchmarks (`tools/TOOL_MAP.md`). The shared core `tools/c2o_core` provides the constants, the Sun-synchronous and β-angle functions used in Chapter 4, and the figure style. This volume proposes four tools of its own: `tools/orbitdyn` for numerical propagation, `tools/odkit` for orbit determination, `tools/deltav` for Δv budgets, propellant and burn planning, and `tools/lifetime`, shared with D3 and L2, for lifetime and disposal compliance. None is built at this edition, so the analysis scripts carry their own implementations, which are the seeds of the tools. Appendix C lists the benchmarks each tool must pass and what the scripts already achieve against them. The lifetime calculations of Chapters 5 and 15 use the disposal model of the MIT-licensed `spacecdf-common` package, which also serves the propulsion and disposal seat of SpaceCDF, the concurrent design tool of D1, so the first estimate made in D1 and the analysis in this book come from the same density table and solar-cycle model.

**Licences at the boundary.** The tools are MIT and the book is CC BY 4.0; the simulator is GPL-3.0 and is run as a separate program or read as data, never imported into an MIT tool. The NRLMSIS density model is distributed under NRL's own terms; the scripts use the reader's local pymsis installation and the book does not redistribute the model.

---
title: "Launch: Interfaces and Procurement — An Open Textbook on Getting a Small Spacecraft to Orbit"
authors: "Franz Newland"
version: "OER edition 1.0 — draft of December 2026"
licence: "CC BY 4.0"
language: en
toc: true
---

# Launch: Interfaces and Procurement

*An Open Textbook on Getting a Small Spacecraft to Orbit*

Franz Newland

Volume V2 of the open space book series

Licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0)

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on the stretch of a small-spacecraft project that design courses tend to leave to a final paragraph: getting a finished flight model off the bench, through a launch provider's requirements and onto a launcher, and handing it, alive, to the team that will fly it. It covers choosing and buying a launch, reading the launch provider's and the dispenser maker's documents, proving that the spacecraft survives the launch and cannot harm the launcher or the other passengers, running the launch campaign, and the separation, first contact and hand-over at the end of it. It also covers the licences, the registration and the insurance that a launch provider will ask to see before it integrates anything.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and are about to take a CubeSat through launch integration, and for the systems engineer or project manager who will sign the launch contract. Most of what it teaches applies to any spacecraft on a rideshare; the numbers are worked for one.

## The series and where this book sits

This is volume V2 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, takes a mission from need to a reviewed design and treats launch as a work-breakdown element and a set of loads; this book is the full treatment behind that. Volume O1, *Spacecraft Mission Operations*, starts at separation; this book ends at the first contact and the hand-over, where O1's Chapter 14 begins. Between the two, V1, *Assembly, Integration and Test*, runs the test campaign whose evidence this book asks for, and the subsystem volumes own the designs this book checks against the launch: S1 for structures and stowed geometry, S2 for temperatures on the pad, S3 for the battery, S4 for detumble, S5 for the propulsion system and its disposal manoeuvre, S6 and S7 for timers and the separation sequence, S8 for the radios. D4, *Product Assurance and Reliability*, owns the hazard and reliability methods behind the safety chapters; L1, *Space Law, Licensing and Export*, owns the law behind Chapter 14; and L2, *Space Sustainability*, owns the debris rules that reach the launch as conditions. Other volumes are referred to by number and title only.

## How the book is organised

**Part I — The launch and its documents (Chapters 1–2)** surveys the routes to orbit for a small spacecraft and works a launch-route trade for EOSAT-1, then shows how to read a launch vehicle user's guide and turn it into a compliance matrix.

**Part II — The physical interface (Chapters 3–4)** treats the launch environment as an interface, with the arithmetic of random-vibration spectra, test levels and quasi-static loads, and then the dispensers and separation systems that hold and release a CubeSat.

**Part III — Contracts and documents (Chapters 5–6)** covers the interface control document and the launch documentation set, and the procurement of a launch: routes, sponsored programmes, the clauses of a launch service agreement, cost and schedule.

**Part IV — Launch safety (Chapters 7–10)** builds the safety data package: hazards, severity and fault tolerance, then the three hazard sources that dominate a CubeSat's safety case (the battery, the pressure system and the radios and deployables) and the inhibits, switches and timers that control them.

**Part V — From verification to orbit (Chapters 11–14)** closes the compliance matrix with evidence and runs the readiness reviews, plans the launch campaign, follows the spacecraft through separation to first contact and hand-over, and sets out the licensing, registration and insurance that the launch interface requires.

**Appendices** hold EOSAT-1's launch ICD and compliance matrix (A), the launch deliverables against time (B), four derivations the chapters use (C), the validation cases of the volume's tool (D), a glossary (E) and the register of design-review findings (F).

Every chapter opens with a short introduction and a list of learning objectives and closes with a summary, problems with numerical answers, and references. Most problems need a calculator or a few lines of Python; some ask you to run a script from the book's sources or to fly a sequence on the open simulator.

## The flight example: EOSAT-1

One spacecraft carries the book, as it carries the rest of the series. EOSAT-1 is a 6U Earth-observation CubeSat with a four-band ocean-colour imager, a dry mass of 12.0 kg and a wet mass of 12.378 kg, an NPT30-I2-class iodine gridded-ion thruster with 0.378 kg of solid iodine and no pressure vessel, a 100 Wh lithium-ion battery, S-band radios at 2 025 and 2 200 MHz and a 1 W UHF beacon at 437.5 MHz. It flies a Sun-synchronous orbit at a mean altitude of 513 km and an inclination of 97.39°, with a local time of ascending node of about 10:00, and is tracked by five high-latitude stations. It is flown on an open-source simulator and mission control system written by the author; its configuration in `sim/configs/eosat1/` is the source of every EOSAT-1 number in this book.

This volume adds the launch: an SSO rideshare on a Transporter-class Falcon 9 mission with EOSAT-1 in an EXOpod Nova 6UXL dispenser slot, the series' reference launch. It also adds the values the configuration does not hold, such as the switch architecture, the maximum expected operating pressure of the former propellant tank that Chapter 9 keeps as its worked example, the campaign timeline and the licensing jurisdiction. Each is defined once in the volume's `EOSAT1_EXTENSIONS.md` (X1–X10) and marked `[EXTENSION]` where it is first used.

EOSAT-1 was designed before this book was written, and taking it through a launch interface exposes problems, which the book works in the open. As configured, EOSAT-1 is 0.378 kg over the CubeSat Design Specification's 6U mass and depends on a dispenser that publishes a larger allowance; the monopropellant tank it carried until 4 December 2026, kept in Chapter 9 as the former module, was a pressure vessel by its pressure alone, with a maximum expected operating pressure of 24.86 bar that needed a 49.7 bar burst demonstration; its battery is 0.8 Wh above the 100 Wh figure of the 6U specification by S3's arithmetic; its first transmission comes 13.33 minutes earlier than the specification allows; a test at the workmanship level alone would fall 4.43 dB short of the rideshare's protoflight level near 925 Hz, so its protoflight random test runs at the 8.19 grms envelope; its body cells only just balance its load while it tumbles stowed after separation; and it will be 4–5 km from its upper stage when its antenna deploys. Each problem is worked where it arises and recorded as a design-review finding, numbered V2-DR-01 to V2-DR-21, with its options and a recommendation. Appendix F collects them. They are teaching cases and open items for the author's rulings, and they are left in the configuration as found, so that the reader can see the analysis that exposed each one.

## Numbers

Every EOSAT-1 number in this book is read from the simulator configuration or computed from it by a script kept with the book's sources, in the volume's `analysis/` folder. The volume's number logs record each value with its unit, script, inputs and an independent check: a limiting case, a second method, a dimensional check or a published benchmark. Inputs that are assumed are labelled as assumptions in the text and the logs. A reader who reruns the scripts should get the numbers printed here; a later edition that changes the configuration reruns them all.

## Using this book with the C2O tools

The series keeps its engineering arithmetic in small open-source Python tools under the MIT licence in the `tools/` folder of the C2O repository ([https://github.com/FNewland/C2O](https://github.com/FNewland/C2O)), so that what the book computes for EOSAT-1 a reader can compute for their own spacecraft. Three are used here.

- **`c2o_core`** reads the EOSAT-1 configuration, holds the series constants and orbit utilities, and sets the figure style used for every plot in the book.
- **`testlevels`** (owned by V1) computes random-vibration levels, envelopes and Miles' responses; Chapters 3 and 11 use it for EOSAT-1's test levels, and it reproduces the published overall levels of the SpaceX rideshare spectrum and the GEVS workmanship spectrum.
- **`launchkit`**, this volume's tool, is planned with modules for dispenser compliance, pressure-system classification and separation geometry. It is not built yet. Appendix D defines its validation cases and runs them with the volume's analysis scripts, which serve as its reference implementation until it exists.

The simulator itself, in `sim/`, is used for the separation sequence and for station passes: Chapter 10 runs it from separation to check the timers, and Chapter 13 compares its pass predictions with the book's own. Its screens and keys are described in O1, Appendix C.

## Conventions

The book uses SI units and British/Canadian spelling. ECSS terms are used throughout, with the NASA equivalent given once where they differ. Telecommand and telemetry names, configuration keys and file names (such as `simulation.yaml phases.separation_timer_s`) are EOSAT-1 identifiers, printed in a monospaced face and not translated. Times are UTC; dates before launch are written L-x, in days (d) or months (M). References are cited as [KEY], keyed to the volume's source list, and a line *[Source: …]* follows a paragraph, table or figure that rests on one source. Regulatory requirements are described as an engineer meets them at the launch interface; nothing in the book is legal advice.

---
title: "Spacecraft Structures — Design, Analysis and Test"
authors: "Franz Newland"
version: "OER edition 1.0 — 2027 (draft)"
licence: "CC BY 4.0"
language: en
toc: true
---

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on the structure of a small spacecraft and the work of the engineer responsible for it: turning a launcher's environment into loads, choosing materials, sizing members, panels and joints by hand, predicting natural frequencies and random responses, building and checking a finite element model with free software, designing a deployable and its release, writing the test specification, running the vibration test and correlating the model with what the shaker showed. It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and want to do this work themselves, and for anyone who has inherited the structure of a CubeSat project and needs to know what a reviewer will ask for.

It is volume S1 of the open space book series. It assumes the content of D1, *Concurrent Spacecraft Design*, in particular its treatment of the CubeSat structure, margins of safety and verification, together with second-year mechanics of materials and an introduction to vibration. It hands its results to O1, *Spacecraft Mission Operations*, which flies the same spacecraft, and to the other discipline volumes named in the text by number and title: S2, *Spacecraft Thermal Control*, for temperatures; S3, *Spacecraft Power Systems*, for the solar wings; S4, *Attitude Determination and Control*, for mass properties and flexibility; S5, *Orbit Determination, Control and Propulsion*, for the tank and thruster; V1, *Assembly, Integration and Test*, for the test campaign; and V2, *Launch Interfaces and Procurement*, for the launcher and dispenser.

**Part I — Requirements and environments (Chapters 1–4)** describes what a structure does for a spacecraft and how the structural engineer's work fits the ECSS phases and reviews (Chapter 1); derives EOSAT-1's quasi-static, sine, random and shock environments from the launcher's and dispenser's documents (Chapter 2); chooses materials and processes and screens them for the space environment (Chapter 3); and turns limit loads into design loads and margins of safety under ECSS-E-ST-32-10, GEVS and NASA-STD-5001 (Chapter 4).

**Part II — Analysis (Chapters 5–10)** sizes the frame as a set of beams and columns (Chapter 5) and the decks, panels and stowed wings as plates and sandwich structures (Chapter 6); designs and checks the bolted, inserted and bonded joints (Chapter 7); predicts modes, effective masses and frequency allocations (Chapter 8); computes random, sine and shock responses (Chapter 9); and builds, checks and runs a finite element model with Gmsh and CalculiX (Chapter 10).

**Part III — Mechanisms and accommodation (Chapters 11–12)** designs the solar-wing hinges, springs and burn-wire releases and links their failure modes to the telemetry an operator sees (Chapter 11), then treats the structural questions that come from the units themselves: the pressurised propellant tank, mass properties, the thrust line, alignment and thermo-elastic distortion, harness and access (Chapter 12).

**Part IV — Test and close-out (Chapters 13–14)** derives the test levels and writes the test specification, predicts the test before it is run and sets its pass criteria (Chapter 13), then correlates the model with the test, recomputes the margins, closes the verification matrix and writes the handover to operations (Chapter 14).

**Appendices** hold the material data used in the book (Appendix A), the validation cases of the analysis methods (Appendix B), derivations that the chapters use without repeating (Appendix C), EOSAT-1's structural data sheet (Appendix D), and the register of design-review findings (Appendix E).

Every chapter opens with its recommended background and a list of learning objectives, and closes with a verification statement, a summary, problems with numerical answers, and references. Most problems need a calculator or a few lines of Python; some ask the reader to rerun or modify one of the book's analysis scripts.

The book follows ECSS terminology for structures (ECSS-E-ST-32 and its family, ECSS-E-ST-33-01 for mechanisms, ECSS-E-ST-10-03 for testing) and gives the NASA equivalent once where it differs (GEVS, NASA-STD-5001, -5002, -5019, -5020). The CubeSat Design Specification, the SpaceX rideshare user's guide and the EXOpod Nova user manual are treated as the binding customer documents, as they would be on a real CubeSat project.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat of 100 × 226 × 366 mm, with a dry mass of 12.0 kg and 0.378 kg of iodine, so 12.378 kg wet at launch, flying a Sun-synchronous orbit at 513 km and 97.39° inclination. It carries a pushbroom ocean-colour imager on its −Z face, an iodine gridded-ion thruster on the −X face, four reaction wheels, two star trackers, an S-band transceiver with a UHF beacon on a tape-spring dipole, and two double-panel deployable solar wings released by burn wires. Its configuration is that of the open simulator and mission control system on which O1 flies it, and every EOSAT-1 number in this book comes from that configuration, from the series baseline the editor keeps for values several volumes share, or from an extension this volume defines. Until 4 December 2026 EOSAT-1 carried a 1U green-monopropellant module with 0.400 kg of propellant and a wet mass of 12.40 kg; Chapters 5 to 11 and 13 still use that module in their worked numbers, as Chapter 1 explains.

For its launch the series baseline puts EOSAT-1 on a SpaceX Transporter-class rideshare in an Exolaunch EXOpod Nova slot fitted for 6UXL rails, because its wet mass exceeds the CubeSat specification's typical 6U figure of 12.00 kg and the 6UXL slot allows 16.0 kg. That exceedance is taught openly as a waiver case (Chapter 1). The protoflight random level the book derives, 8.19 g rms, is the envelope of the launcher's maximum predicted environment plus 3 dB and the GEVS workmanship spectrum (Chapters 2 and 13).

The configuration fixes the masses, the envelope, the orbit, the unit list and the positions of the imager, thruster and star trackers. It does not fix a structural design. This book proposes one: an aluminium 7075-T7351 frame with hard-anodised rails, 6061-T6 decks and brackets, A286 fasteners, a ribbed −Z deck carrying the imager on a pinned and bolted bracket, a propulsion module on struts, and stowed wings held at twelve points. Each such choice is recorded as an extension where it is first made, so that the editor can reconcile it with the other volumes.

### Numbers, extensions and findings

Every computed number in the book is produced by a Python script in the volume's `analysis/` folder and recorded in the number log with its inputs, the date it was run and an independent check: a limiting case, a second method, a dimensional check or a published benchmark. The text and the scripts agree; a reader can rerun any script and see the same value. Inputs are labelled as calculated, estimated with their basis, or assumed. Assumptions are stated in plain words in the text and marked in the number log, and the typical material properties used for teaching are not design allowables, as Chapter 3 and Appendix A explain.

Values that EOSAT-1's configuration does not define, such as a frame material, a hold-down layout or a damping value, are proposed as extensions and marked `[EXTENSION E-nn]` where first used. They are few, and each is argued from the configuration and from open sources.

Where the analysis found a problem in EOSAT-1's baseline, the book presents it as a design-review finding, with the analysis behind it and the options open to the project, and leaves the baseline as it is in the text. The stowed wings cannot lie on the faces the first layout gave them; four hold-down points per wing leave the stowed panel at 14 Hz; the configured tank volume does not fit the configured propulsion module; the thrust line passes too far from the centre of gravity for the wheels to hold a long burn. Appendix E collects every finding with its final identifier, its options and the volume that owns its resolution. A reader who reruns the analyses with better data should expect to find more.

### Conventions

The book uses SI units and British spelling. Accelerations in g are multiples of standard gravity, 9.806 65 m/s². Spectral densities are in g²/Hz, and the root-mean-square acceleration of a spectrum is written g rms. EOSAT-1's body frame has its origin at the geometric centre of the envelope: +X is close to the velocity direction, +Y is the orbit normal, +Z points to zenith and −Z, the imager's boresight, to nadir; the deployment axis in the dispenser is Z. Margins of safety are written MoS and reported to two decimal places (one decimal place when they are large), with the factor chain they include stated beside them. Configuration files are cited by name (for example `prop.yaml`) and are part of the book's public sources. Source lines under tables and figures name the script that produced the numbers.

# Using This Book with the C2O Tools

The open space book series is accompanied by C2O, a repository of open engineering tools for spacecraft design, development and assembly, integration and test, released under the MIT licence in the repository's `tools/` folder. The tool map plans three tools for the work in this book: `struct`, for loads, factors, margins, beams, plates, joints, modal estimates and random response; `fe_bridge`, a scripted route from a parametric model through Gmsh to CalculiX or code_aster and back; and `testlevels`, shared with V1, for test levels, margins, durations and tolerances. Each tool is planned as a small Python package with a command-line interface, YAML input files, and tests that reproduce published benchmark cases.

`testlevels` has since been released in `tools/testlevels/`, and its benchmark set reproduces the SpaceX MPE, the GEVS spectra and EOSAT-1's 8.19 g rms envelope; `struct` and `fe_bridge` had not been released when this edition was drafted. Every method the book uses is therefore implemented in the volume's own analysis scripts, one or more per chapter, which use only the Python standard library, NumPy, SciPy and PyYAML. The scripts follow the equations of the text and are written to be read: each starts with a statement of its inputs and their sources, computes the worked examples in the order the chapter presents them, runs its independent checks, and writes its results to a JSON file in `analysis/out/` that the figure scripts and later chapters read. Appendix B collects the validation cases of the methods as the scripts compute them. When the tools are released, the scripts become their first users and their tests, and the worked examples can be rerun through the tools' command-line interfaces with the same inputs.

**What you need.** Python 3.11 or later with NumPy, SciPy, matplotlib and PyYAML runs every analysis and figure script. The finite element chapter uses Gmsh 4.15 and CalculiX; their results are cached with the sources, so the book's numbers can be reproduced without the solvers, and a reader who installs them can rerun the models. The simulator itself is needed only for the problems in Chapter 11 that fly a deployment failure.

**How to rerun a number.** Each number in a worked example traces to a row of the chapter's number log, which names the script and the inputs. Running the script from the repository root, for example `python3 books/S1-spacecraft-structures/analysis/ch12_tank.py`, prints the values and writes the JSON file. Changing an input in the script, such as an assumed temperature or a bolt pattern, and rerunning it is the quickest way to see how sensitive a result is, and several problems ask the reader to do exactly that.

**How the scripts read EOSAT-1.** The scripts read the simulator configuration directly from `sim/configs/eosat1/` and never write to it. Values the configuration does not define are written in the scripts with a comment naming the extension or the assumption. If the configuration changes in a later edition, rerunning the scripts updates every number that depends on it.

**Using the scripts on another spacecraft.** The scripts are written for EOSAT-1, and most of them read a handful of masses, dimensions and spectra at the top. Replacing those inputs with another spacecraft's values, and the launcher's spectrum with another launcher's, gives a first structural analysis of that spacecraft. A capstone team that does this should still check every result against its own independent route, as the book does, before it uses one in a review.

---
title: "Optical Payloads — Designing, Calibrating and Flying an Earth-Observation Imager"
authors: "Franz Newland"
version: "OER edition 1.0 — 2027"
licence: "CC BY 4.0"
language: en
toc: true
---

# How to Use This Book

This is an open textbook on the work of a payload engineer: how a visible and near-infrared imaging instrument for a small satellite is specified, designed, analysed, calibrated, tested, commissioned and handed to the people who will fly it. It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and now want to do the work of a payload team, and for systems engineers who must judge whether a supplier's instrument numbers hold together.

It is volume P1 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, sizes a payload as one box among many in a concurrent design; this book opens the box. It takes from D1 the requirements method, the trade-study method and the margin policy, and it ends where volume O1, *Spacecraft Mission Operations*, begins: with the constraints, limits and procedures that operations needs. The platform disciplines that keep the instrument alive appear as interfaces, each owned by its own volume: S1, *Spacecraft Structures*, for the mount; S2, *Spacecraft Thermal Control*, for the thermal model of the focal plane and the lens; S4, *Attitude Determination and Control*, for pointing and jitter; S6, *Onboard Computers and FPGAs*, and S7, *Flight Software*, for onboard data handling; S8, *Spacecraft Communications*, and O2, *Signals from Orbit*, for the downlink; V1, *Assembly, Integration and Test*, for the spacecraft-level campaign; D3, *Space Environment*, for the radiation that ages the detector. Radio-frequency and radar payloads are the subject of P2, *RF Payloads*. Each volume stands on its own and the others are cited by number and title only.

**Part I — From mission need to instrument requirements (Chapters 1–2)** traces an Earth-observation need through a science traceability matrix to verifiable instrument requirements and places EOSAT-1's imager among flown instruments (Chapter 1), then works out the imaging geometry, sampling, coverage, revisit and illumination of a pushbroom in a Sun-synchronous orbit (Chapter 2).

**Part II — Designing the instrument (Chapters 3–9)** sizes the optics from the requirements and chooses their form (Chapter 3), treats aberrations, diffraction and focus (Chapter 4), the detector and its noise (Chapter 5), radiometry and the signal chain from the scene to the electrons (Chapter 6), the modulation transfer function and the image-quality budget with its allocations to the platform (Chapter 7), the spectral bands and their filters (Chapter 8), and what an ocean-colour mission demands of a 33 m imager (Chapter 9).

**Part III — Calibration and data (Chapters 10–11)** develops pre-flight, on-board and vicarious calibration and its uncertainty (Chapter 10) and the payload data chain from the focal plane to the ground, with CCSDS compression and the data budget (Chapter 11).

**Part IV — Building, testing and flying it (Chapters 12–14)** turns the design into interface requirements on thermal control, structure, cleanliness and stray light, collected in the payload interface control document (Chapter 12), plans the instrument's assembly, alignment, optical and environmental tests and its verification matrix (Chapter 13), and follows the instrument through commissioning, in-flight characterisation and trending to the hand-over to operations (Chapter 14).

**Appendices.** Appendix A gathers the EOSAT-1 imager baseline: every configuration value used, every extension the book adds and the configuration inconsistencies found. Appendix B collects the derivations, each with its check. Appendix C describes the software the worked examples use and the validation cases a future imager tool must pass. Appendix D lists symbols, units and a glossary with ECSS terms and their NASA equivalents. Appendix E points to the open data and software. Appendix F is the register of design-review findings.

Every chapter opens with a short paragraph and its learning outcomes, works at least one full numerical example on EOSAT-1 (inputs with their sources, method, result with units, and an independent check), and closes with a summary, problems with answers and a list of the sources it cites.

### The flight example: EOSAT-1 and its imager

One spacecraft carries the series. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg (12.40 kg wet), flying a Sun-synchronous orbit at a mean altitude of 513 km and an inclination of 97.39°, with a local time of ascending node of about 10:00. It is flown on an open-source simulator and mission control system written by the author, and every volume of the series uses the same configuration.

The instrument this book designs is EOSAT-1's ocean-colour imager. The configuration fixes its geometry: a pushbroom with 8192 pixels of 5.5 µm across track behind an 84.5 mm focal length, digitised to 12 bits, imaging in four bands centred at 443, 560, 665 and 865 nm. At 513 km that gives a ground sample distance of 33.4 m, a field of view of 29.856° and a swath of about 273 km. The configuration also fixes the instrument's thermal behaviour (a focal plane cooled to −15 °C by a 15 W cooler, with a readiness band and limits), its power and mass (5.5 W imaging, 2.4 W standby, 1.1 kg), its modes and commands, its calibration hardware (a shutter, a lamp and a filter wheel) and its data handling (CCSDS 123 compression into a 20 000 MB store). It does not define an aperture, an optical form, the detector's noise, the optical transmittance, the image-quality budget or the calibration plan. This book designs those, records each as a declared extension, and so arrives at a complete instrument whose every number can be rerun. Where the analysis shows that a configured value is inconsistent, or that it would fail a margin, the book says so as a design-review finding and leaves the configuration unchanged.

### Numbers

Every EOSAT-1 number in this book comes from the simulator configuration frozen for this edition (`sim/configs/eosat1/`), from the series baseline of shared values, from an extension recorded in the volume's `EOSAT1_EXTENSIONS.md`, or from a calculation on them. Every computed number is produced by a Python script in the volume's `analysis/` folder and recorded, with its inputs and an independent check (a limiting case, a second method, a dimensional check or a published benchmark), in the number logs: `NUMBERS.md` for the six headline results H1–H6 that the whole book rests on, and `analysis/NUMBERS_chNN.md` for each chapter. Source lines under paragraphs, tables and figures name the script or the configuration file. Inputs that are assumptions are labelled as such where they are used.

### Regulatory statements

An imager that looks at the Earth brings its operator under remote-sensing law, and its parts and data under export control. The book says so where the design meets those rules (Chapters 1, 2, 5 and 11) and leaves the rules themselves to L1, *Space Law, Licensing and Export Control*.

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

### Conventions

The book uses SI units and British/Canadian spelling, with radiance in W m⁻² µm⁻¹ sr⁻¹ as the IOCCG reports use it. ECSS terminology is used throughout, with the NASA equivalent given once in Appendix D. Parameter names (such as `payload.fpa_temp`), parameter identifiers (such as 0x0601) and command mnemonics (such as `PAYLOAD_CAPTURE`) are EOSAT-1 identifiers and are printed in a monospace face. Commissioning cards are cited by their simulator identifiers (for example COM-012), as printed in O1. Extensions are marked [EXTENSION X-nn] where first used, and design-review findings carry identifiers of the form P1-DR-nn, listed in Appendix F.

# Using This Book with the C2O Tools

The book's numbers can be reproduced, and its methods applied to another instrument, with software that is all open.

**The analysis scripts.** Each chapter's numbers come from short scripts in `books/P1-optical-payloads/analysis/`, named after the chapter (`ch06_radiometry.py`, `ch12_thermal_interface.py`, and so on). They need Python 3 with numpy, scipy, matplotlib and PyYAML, read the EOSAT-1 configuration directly, and write a JSON file of results beside themselves. Run from the repository root, for example `python3 books/P1-optical-payloads/analysis/00_baseline_check.py`. The figure scripts in `figures/scripts/` read those JSON files and draw every plot in the book. To study a different instrument, copy a script and change its inputs: the scripts are written to be read.

**The EOSAT-1 simulator.** The payload model in the simulator (`sim/`) implements the instrument's modes, commands, calibration state machine, focal-plane thermal control and image catalogue. Flying the commissioning cards of Chapter 14 on it shows what each gate and limit of the payload means from the console, and it lets a team rehearse the instrument-level functional tests of Chapter 13 before hardware exists.

**The C2O engineering tools.** The series' tools live in `tools/` under the MIT licence, with a tool map at `tools/TOOL_MAP.md`. This book uses `testlevels` (tool T5) for the vibration and thermal-vacuum test levels of Chapters 12 and 13, so that its levels agree with those of S1, S2 and V1. An optical-payload budget tool (T15 in the tool map, proposed in this volume's `TOOLS.md` as `eo_imager`) is planned but not yet built; until it is, the analysis scripts carry its equations themselves, and Appendix C lists the validation cases it must reproduce, with the values this book's scripts give for each.

**SpaceCDF.** Readers of D1 will know SpaceCDF's first-cut payload sizing. Chapter 1 starts from it and shows where a payload engineer must go further.

**Open data and software.** HawkEye and other flight data, RadCalNet calibration data, SeaDAS, libRadtran, prysm, POPPY, RayOptics and libaec are described in Appendix E with where to get them and what their terms are.

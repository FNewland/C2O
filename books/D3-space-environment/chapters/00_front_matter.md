---
title: "The Space Environment and Its Effects — An Open Textbook for Spacecraft Engineers"
authors: "Franz Newland"
version: "OER edition 1.0 — draft, December 2026"
licence: "CC BY 4.0"
language: en
toc: true
---

# The Space Environment and Its Effects

*An Open Textbook for Spacecraft Engineers*

Franz Newland

Volume D3 of the open space book series

Licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0)

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# Preface

### Who this book is for

A spacecraft is designed for an environment that nobody on the project can visit. Its electronics must survive a dose of ionising radiation accumulated over years and the occasional heavy ion that flips a bit; its surfaces are eroded by atomic oxygen, browned by ultraviolet light and struck by dust; its orbit decays at a rate set by the Sun's activity a decade ahead; and its operators must decide, when a storm arrives, which of its symptoms are the environment and which are faults. This book teaches an engineer to specify that environment, compute what it does to the spacecraft, show that the design survives it, and hand operations a plan for living with it.

It is written for final-year undergraduates, graduate students and early-career engineers who have met mission design in D1, *Concurrent Spacecraft Design*, and now need to do environment and effects work on a project: write the environment specification, run the dose and upset-rate analyses, choose materials, size the shielding and protection, check the disposal plan and prepare the space-weather operations. It assumes calculus, introductory physics and the orbital mechanics of a first course; everything specific to the space environment is derived where it is used.

### How the book is organised

**Part I: The environment (Chapters 1–4)** describes the sources: the Sun, the solar cycle and the indices that measure its activity; Earth's magnetic field and the magnetosphere, including the coordinates that index the radiation belts; the trapped radiation belts and the South Atlantic Anomaly; and solar particle events, galactic cosmic rays and the geomagnetic shielding that filters them.

**Part II: Radiation effects (Chapters 5–8)** follows particles into matter: stopping, range, dose, LET and NIEL; total ionising dose, dose–depth curves, sector analysis and shielding; single-event effects and rate prediction with EDAC and scrubbing; displacement damage in solar cells and detectors, and radiation hardness assurance.

**Part III: Plasma, atmosphere and surfaces (Chapters 9–12)** covers spacecraft charging in the ionosphere and the auroral zones; the neutral atmosphere, atomic oxygen and ultraviolet; vacuum, outgassing and contamination of optics; and the thermal environment of Sun, albedo and Earth infrared.

**Part IV: The orbital environment and the spacecraft (Chapters 13–15)** treats the geomagnetic field as attitude control sees it, drag with lifetime and disposal compliance, and micrometeoroids and orbital debris.

**Part V: Environment engineering in the project (Chapter 16)** assembles the environment specification, allocates and verifies the requirements that flow from it, and builds a space-weather operations plan with an anomaly-attribution method.

**The appendices** hold the constants and conversions (A), the derivations the chapters quote (B), the validation cases of the analysis tools (C), the complete EOSAT-1 environment specification (D), a glossary (E), the open data sources and how to cite them (F), and the register of design-review findings raised by the analysis (G).

Every chapter opens with its background and learning objectives and closes with a summary, problems and their numerical answers. Each chapter's worked example is computed on EOSAT-1 and ends with the sanity checks that a reviewer would apply.

### How to read it

The parts can be read in order, as a course, or from the chapter a project needs. A radiation engineer can start at Part II and go back to Chapters 3 and 4 for the spectra; a mission analyst concerned with lifetime can read Chapters 1, 10 and 14; an operations engineer preparing a space-weather plan can read Chapters 1, 7, 13, 14 and 16. Chapter 16 and Appendix D draw on all the others and are the place to see how the pieces fit.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat with a dry mass of 12.0 kg (12.378 kg wet with the 0.378 kg of iodine of its ion thruster), carrying an ocean-colour imager with bands at 443, 560, 665 and 865 nm. It flies a Sun-synchronous orbit with a TLE mean motion of 15.24 revolutions per day, an inclination of 97.39° and a local time of ascending node near 10:00, with a configured mean altitude of 513 km; on the WGS-84 ellipsoid its mean geodetic altitude is 505.8 km, and Chapter 1 explains the difference. Its design life is three years, with a two-year active phase from the TLE epoch of 20 August 2026, on the declining side of solar Cycle 25. It carries reaction wheels and magnetorquers, a cooled detector, a green-monopropellant module for drag make-up and disposal, an onboard computer with EDAC memory and redundant units, so it meets the environment in all the ways a textbook needs.

EOSAT-1 is flown on an open-source simulator and mission control system written by the author, and its values come from that simulator's configuration (`sim/configs/eosat1/`), from the series baseline the volumes share (`books/kit/EOSAT1_SERIES_BASELINE.md`), and from a small number of extensions this volume defines once and marks where first used, such as the 2.5 mm aluminium-equivalent shielding around the avionics `[EXTENSION X-1]`. The same spacecraft is designed in D1 and operated in O1, *Spacecraft Mission Operations*, and every subsystem volume of the series uses it.

### How this volume connects to the others

The book takes the mission design, the orbit selection and the first-cut environment estimates of D1 and replaces them with computed environments and effects. It hands its results to the volumes that design against them: dose, upset rates and RHA to D4, *Product Assurance and Reliability*, S6, *Onboard Computers and FPGAs*, and S7, *Flight Software*; solar-cell degradation and arcing limits to S3, *Spacecraft Power Systems*; thermal cases and coating degradation to S2, *Spacecraft Thermal Control*; the field model and disturbance torques to S4, *Attitude Determination and Control*; density, decay and lifetime to S5, *Orbit Determination, Control and Propulsion*; shielding, MMOD and materials constraints to S1, *Spacecraft Structures*; contamination and detector damage to P1, *Optical Payloads*; test items to V1, *Assembly, Integration and Test*; lifetime and debris evidence to L1, *Space Law, Licensing and Export*, and L2, *Space Sustainability*; and the space-weather plan and attribution method to O1. Where another volume owns a value, this book cites it by volume and title and does not redefine it.

### Design-review findings

Analysis of a real design finds problems, and EOSAT-1 is treated as a real design. Where a chapter's analysis shows a margin that does not close or a configuration value that disagrees with the physics, the problem is written up as a design-review finding with its options and a recommendation, and left for the project to resolve. Appendix G collects them with their final identifiers (D3-DR-nn). They include the simulator's reversed geomagnetic field, a disposal perigee that meets the five-year rule only on the median solar forecast, and a memory-error monitor that would keep the onboard computer scrubbing for half of each day in a severe solar-particle event.

### Numbers and sources

Every computed number in the book is produced by a Python script in the volume's `analysis/` folder, recorded in its number logs with its inputs and an independent check, and quoted in the text exactly as the script prints it. Environment models are taken only from open sources, and every reference was looked up and checked before it was cited; closed sources appear as further reading only. Labels in the number logs distinguish calculated values, estimates with their basis, and assumptions; the text says in plain words when a value is assumed.

# Using This Book with the C2O Tools

The book's calculations use four kinds of open software.

- **The volume's analysis scripts** (`books/D3-space-environment/analysis/`). Each chapter's numbers come from scripts named `chNN_<topic>.py`, which read the EOSAT-1 configuration as data and write a JSON file of results beside the script; `chNN_problems.py` computes the answers to the problems. They need Python 3, NumPy, SciPy, PyYAML, `sgp4`, `pymsis` (NRLMSIS 2.x) and, for the radiation chapters, SpacePy with its IRBEM library. Data files they download once (the SWPC forecast, the GFZ index series, NIST tables) are cached in `analysis/data/`.
- **The figure scripts** (`figures/scripts/`), one per figure, which read the analysis results and redraw the figures in the series style (through `tools/c2o_core` for Chapters 13 to 16, and through local style modules with the same settings for Chapters 1 to 12).
- **The C2O engineering tools** (`tools/`, MIT licence). The shared core package `c2o_core` supplies constants, the read-only EOSAT-1 loader and the figure style. The tool map (`tools/TOOL_MAP.md`) assigns three environment tools to this volume: `radenv` (trapped and solar spectra, dose–depth, SEE rates, displacement damage), `orbenv` (density, atomic oxygen, drag lifetime) and `mmod` (meteoroid and debris flux and impact risk). All three now exist in `tools/` with source, tests and a validation file each. They were built after the chapters were drafted, so the chapters still compute with their own scripts, which were the prototypes of those tools; Appendix C lists the validation cases set for each tool, and each tool's `VALIDATION.md` records the cases it reproduces.
- **The EOSAT-1 simulator** (`sim/`, GPL-3.0), whose configuration supplies the spacecraft's values and whose telemetry, monitoring and failure-injection definitions are used in Chapters 7, 13 and 16. The scripts read its files but do not import its code.

External open models and services are listed in Appendix F, with their access conditions: some, such as SPENVIS, CRÈME, AE9/AP9, ORDEM and MASTER, need a free account or usage agreement and cannot be redistributed, so the book explains how to use them and defines the comparison runs a reader can make.

None of the software is needed to read the book. A reader who wants to check a number, change an assumption or apply a method to another spacecraft can do so by editing one input and rerunning one script.

### Conventions

The book uses SI units and British/Canadian spelling. ECSS terms are used first, with the NASA equivalent given once. Doses are in rad(Si) or krad(Si), LET in MeV·cm²/mg, fluences in particles per cm², densities in kg/m³ and magnetic fields in nanotesla or microtesla. F10.7 is in solar flux units and is the observed value unless stated. Altitudes are WGS-84 geodetic unless the configured 513 km label is meant, and the text says which. Parameter names (such as `obdh.seu_count`) and command mnemonics (such as `OBC_MEMORY_SCRUB`) are EOSAT-1 identifiers; operations cards are named by their numbers in O1 (NOM-006, CTG-010). Times are UTC.

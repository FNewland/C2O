---
title: "RF Payloads — An Open Textbook on Radio-Frequency Payloads for Small Satellites"
authors: "Franz Newland"
version: "OER edition 1.0 — draft"
licence: "CC BY 4.0"
language: en
toc: true
---

# RF Payloads

**An Open Textbook on Radio-Frequency Payloads for Small Satellites**

Franz Newland

Volume P2 of the open space book series

Licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0)

---

# Preface

This is an open textbook on the radio-frequency payloads that small satellites fly: receivers that listen to signals other people transmit, radiometers that measure the thermal noise of the Earth and its atmosphere, and radars that send their own pulses and record the echoes. It teaches a reader to design such a payload, analyse it, verify it and hand it to the team that will operate it.

### Who it is for

The book is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and link budgets at the level of volume D1, *Concurrent Spacecraft Design*, and who now want to do the work of an RF payload engineer. It assumes the decibel, the link budget and the idea of a noise temperature, and builds from there. Readers coming from radio engineering will find the space environment, the spacecraft bus and the operations machinery treated in the same way, through worked examples on one spacecraft.

### How the book is organised

**Part I — Foundations (Chapters 1–5)** classifies RF payloads and writes down what they ask of the spacecraft (Chapter 1), builds receiver noise and sensitivity from $kTB$ and the emitter-to-satellite link budget (Chapter 2), treats the antennas a payload can carry on a small body (Chapter 3), the front end and its self-interference problems (Chapter 4), and the converters, software-defined radios and on-board processing that turn samples into products, with the downlink capacity they must fit (Chapter 5).

**Part II — Signals of opportunity (Chapters 6–8)** applies the foundations to three receivers: AIS from ships (Chapter 6), ADS-B from aircraft (Chapter 7), and spectrum monitoring and the geolocation of emitters (Chapter 8).

**Part III — Remote sensing with radio (Chapters 9–13)** turns to instruments: microwave radiometry (Chapter 9), GNSS radio occultation (Chapter 10), GNSS reflectometry (Chapter 11), the fundamentals of synthetic aperture radar (Chapter 12), and the question of how small a SAR can be and whether EOSAT-1 could carry one (Chapter 13).

**Part IV — From bench to orbit (Chapters 14–15)** verifies an RF payload on the bench, on the antenna range, in the EMC and thermal-vacuum chambers and in orbit (Chapter 14), and hands it to operations with its modes, plans, housekeeping, commissioning card and data policy (Chapter 15).

**Appendices** collect the noise, decibel and link-budget formulae (A), the signal formats the receivers decode (B), the analysis scripts, the planned payload tool module and the validation cases (C), laboratory exercises with software-defined radios (D), a glossary (E), and the register of the design-review findings raised in the chapters (F).

Each chapter opens with its recommended background and learning objectives and closes with a summary and problems with numerical answers. A reader who wants to follow one payload from start to finish can read Chapters 1–7 and 14–15, which carry the running example below. Chapters 9–13 can be read in any order after Part I.

### Regulatory statements

RF payloads meet the law at several points: spectrum allocations and licences, the rules on receiving other people's signals, remote-sensing licensing and export control. The book says where a design decision meets them (Chapters 1, 8, 10 and 15 and Appendix D) and leaves the rules themselves to L1, *Space Law, Licensing and Export Control*.

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

### The flight example: EOSAT-1 and EOSAT-1/AIS

Every volume of the series uses EOSAT-1, a 6U Earth-observation CubeSat in a 513 km sun-synchronous orbit at 97.39° inclination, with a dry mass of 12.0 kg and a wet mass of 12.378 kg, an ocean-colour imager, S-band TT&C on a three-rung downlink (1, 16 and 128 kbit/s), a UHF beacon, a 100 Wh battery on a 28.8 V bus, and five high-latitude ground stations. It is flown on the author's open-source simulator, and its configuration is the source of every EOSAT-1 number in the book.

EOSAT-1 carries no RF payload. This book therefore defines one design-study variant, **EOSAT-1/AIS**: the same bus, orbit, TT&C, power system, ground network and operations, hosting a software-defined AIS receiver with two deployable VHF monopoles. Its seven extensions (E1–E7: the payload unit and power line, the antennas, the front end, the storage segment, the data products, the mass and the modes and housekeeping) are defined once in the volume's `EOSAT1_EXTENSIONS.md` and summarised in Chapter 1. They do not change the simulator configuration. AIS was chosen because it is the most-flown RF payload on small satellites, its signal and its satellite detection are specified in open ITU documents, it fits a 6U in mass, power and volume, and its problems (a wide-angle antenna, colliding messages, Doppler, a data volume that strains the downlink) exercise the method of every chapter.

The other payload classes are worked as what-if studies on the same bus: an ADS-B patch, a 183 GHz radiometer, a radio-occultation receiver, a reflectometry receiver and an ICEYE-class SAR. Their inputs are stated as assumptions, and nothing from them is carried into EOSAT-1/AIS or the baseline. Several of the what-ifs end with a clear answer about what EOSAT-1 could not do, and why; Chapter 13 is the starkest, finding that a small SAR's take would pull the EOSAT-1 bus below its load-shed level within five seconds.

### Design-review findings

Where the analysis exposed a problem in the EOSAT-1 baseline or in the variant, the chapter presents it as a design-review finding, with the options, the analysis behind them and a recommendation, and Appendix F collects all ten. They range from a field-of-view conflict between the zenith monopole and a star tracker's baffle (P2-DR-03) and a UHF beacon that would drive the AIS front end into compression (P2-DR-04), through a downlink capacity that the volume's own baseline check had overstated by a factor of 1.9 (P2-DR-06), to a noise-temperature requirement that no field-calibrated noise source could verify (P2-DR-09). The chapters leave the baseline unchanged and record each finding for the author's ruling.

### How this volume connects to the others

The book takes its link-budget algebra, budgets and margins and verification vocabulary from D1, *Concurrent Spacecraft Design*, and its card format, payload position, contact statistics and number log from O1, *Spacecraft Mission Operations*. It leaves the TT&C link to S8, *Spacecraft Communications*, the demodulation chain in depth to O2, *Signals from Orbit*, and law and licensing to L1, *Space Law, Licensing and Export*. It hands to other volumes the payload's power line (S3), its pointing and antenna accommodation needs (S4, S1), its dissipation and temperature limits (S2), its processing and software load (S6, S7), its tests (V1) and its cards (O1). Other volumes are cited by number and title, and each stands on its own.

### Numbers, sources and checks

Every computed number in the text comes from a script in the volume's `analysis/` folder, was run, and is recorded with its inputs and an independent check (a limiting case, a second method, a dimensional check or a published benchmark) in the volume's number logs. Inputs are labelled as read from the EOSAT-1 configuration, from the O1 number log, from an extension, or as an assumption stated in the text. Every reference was looked up and confirmed with its title, authors, year and identifier; open sources are preferred, and sources under non-commercial or closed licences are cited and paraphrased but nothing is adapted from them. Figures are drawn by scripts from first principles or from open data; none is copied from a source.

### Conventions

The book uses SI units and UK spelling, as the other volumes do. Decibel quantities name their reference (dBW, dBm, dBi, dB-Hz, dBsm). Noise temperatures are in kelvin with $T_0$ = 290 K. ECSS terminology is used, with the NASA equivalent given once where they differ (for example the ECSS verification methods test, analysis, review of design and inspection, against NASA's test, analysis, demonstration and inspection). EOSAT-1 parameters, commands and configuration keys are printed in a monospaced face, for example `subsystems/ttc.yaml` or `rfp.noise_floor_ch1`; identifiers proposed by this book for the variant are marked as proposals where they first appear.

---

# Using This Book with the C2O Tools

The open space book series is backed by C2O, a collection of open engineering tools and the EOSAT-1 simulator. This book uses them in three ways.

**The EOSAT-1 configuration.** The simulator's configuration in `sim/configs/eosat1/` (orbit, geometry, subsystems, telemetry, procedures) is read by the book's scripts as data. Where the book quotes an EOSAT-1 value, its source line names the configuration file and key. The scripts never import simulator code, which is published under the GPL; where the book needs a simulator function (SGP4 orbit propagation, the planner's budget tracker, the signal pipeline's GMSK modulator), it reimplements the part it needs so that the analysis can be released under CC BY with MIT-licensed code.

**The volume's analysis scripts.** Each chapter's numbers come from one or two Python scripts in `analysis/` (Appendix C, Table C.1) and each figure from a script in `figures/scripts/`. They need Python 3.10 or later with `numpy`, `scipy`, `matplotlib`, `pyyaml` and `sgp4`. A reader can rerun any script, change an assumption in its inputs block and see what changes; the problems are designed to be solved by hand and checked this way.

**C2O tools.** The C2O tool map assigns the spacecraft-side link budget, antenna and receiver models to tool T14, `sclink`, owned by S8, with this volume contributing a payload module for receiver sensitivity, detection probability, radiometer and SAR budgets. That tool did not exist when this edition was drafted, so the chapter scripts are its reference implementation and Appendix C lists the validation cases it must pass. Chapter 14 uses the existing tool T5, `tools/testlevels`, for its thermal-vacuum test temperatures. The laboratory exercises of Appendix D use open-source software outside C2O: GNU Radio, AIS-catcher, pyModeS and recordings from the SatNOGS network.

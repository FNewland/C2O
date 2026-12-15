---
title: "Spacecraft Communications — Transceivers and Antennas"
subtitle: "An Open Textbook on the Spacecraft Side of the Radio Link"
authors: "Franz Newland"
series: "Open space book series, volume S8"
version: "OER edition 1.0 — draft of 1 December 2026"
licence: "CC BY 4.0"
language: en
toc: true
---

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on the radio of a small spacecraft: the transmitters, receivers, modems, amplifiers, antennas, cables and filters that carry its telecommands up and its telemetry down, and the analysis, test and paperwork that take that radio from a requirement to a working link in orbit. It is written for the engineer who owns the radio on a small spacecraft project, and for final-year undergraduates, graduate students and early-career engineers who want to do that job. It assumes the link-budget basics of a first course or of *Concurrent Spacecraft Design* (D1), Chapter 11, and builds from there to the spacecraft-side detail a design review expects.

It is volume S8 of the open space book series. D1, *Concurrent Spacecraft Design*, takes a mission from need to a reviewed design and sizes its telemetry, tracking and command (TT&C) subsystem in a few pages. O2, *Signals from Orbit*, treats the other end of the link: ground antennas, noise, demodulation, synchronisation and decoding, and the measurement of a received signal. This book sits between them. It stops at the spacecraft's antenna aperture on the downlink and starts there on the uplink, and where both books need the same equation (free-space loss, $E_b/N_0$) it states it in one line and refers to O2 for the derivation. What it derives instead are the things O2 does not: EIRP chains, spacecraft G/T and receiver sensitivity, encoders and modulators as hardware, power-amplifier linearity and heat, spacecraft antennas and their patterns on a body, matching and feed networks, electromagnetic compatibility, RF verification, and the data a licence application and an operations team need. O1, *Spacecraft Mission Operations*, flies the spacecraft that this book's radio serves, and its cards and number log are cited wherever the radio meets the operator.

**Part I: The radio and its spectrum (Chapters 1–3)** sets out what the radio does and how its requirements are written, the ITU framework of bands and allocations and the frequency plan, and the link budget from the spacecraft's side.

**Part II: Signals and the transceiver (Chapters 4–7)** covers modulation for the spacecraft transmitter, channel coding and framing on board, transceiver architectures and software-defined radios, and power amplifiers and the transmit chain.

**Part III: Antennas (Chapters 8–11)** develops antenna fundamentals for the spacecraft engineer, wire and deployable antennas, patches, helices, horns, arrays and reflectarrays, and the accommodation of antennas on the spacecraft body.

**Part IV: Feeds, compatibility and verification (Chapters 12–15)** treats transmission lines, connectors, filters and matching; EMC, interference and self-compatibility; RF verification from unit test to the compatibility test with the ground station; and the licensing interface and hand-over to operations.

**Appendices** give decibels, constants and units (A), the EOSAT-1 RF data sheet generated from the simulator configuration (B), the validation cases for the proposed C2O tools (C), a map of the standards used (D), a glossary (E) and the register of design-review findings raised in the book (F).

Every chapter opens with a short paragraph and its learning outcomes and closes with a summary, problems with numerical answers, and references. The worked examples follow one pattern: inputs with their sources, method, result with units, a sanity check by an independent route, and a note on how the result would be verified. Most problems need a calculator or a few lines of Python; some ask you to run or modify the scripts that produced the book's numbers.

### The flight example: EOSAT-1

One spacecraft carries the book, as it carries every volume of the series. EOSAT-1 is a 6U Earth-observation CubeSat with an ocean-colour imager, 12.0 kg dry and 12.378 kg wet, in a 513 km Sun-synchronous orbit at 97.39° inclination. Its radio has two independent chains. The prime chain is a cold-redundant S-band transceiver receiving telecommands at 2025.0 MHz and 4 kbit/s and transmitting telemetry at 2200.0 MHz on a three-rung ladder: a 1 kbit/s SAFE rung for the bootloader and contingencies, a 16 kbit/s LOW rung for routine operations, and a 128 kbit/s HIGH rung for image dumps. It radiates through two patches on the zenith and nadir faces, selected by a switch; the book treats them as body-mounted and reads the configured burn wire as releasing the UHF dipole (finding S8-DR-01). The second chain is a separate UHF beacon at 437.5 MHz on a deployable dipole, carrying one housekeeping packet and nothing else, so that a dead S-band chain does not hide a live computer. Five high-latitude stations, from Svalbard to Troll, receive it.

EOSAT-1 is flown on the author's open-source simulator and mission control system, whose configuration files are the authority for every EOSAT-1 value in the book. Where this volume needed a value the configuration does not define (a noise figure, a patch substrate, an implementation-loss breakdown), it proposes one in its extensions file, marks it `[EXTENSION]` where first used, and keeps it consistent with the configuration. Where the analysis showed that a configured value does not hold together with the others, the book presents the problem as a design-review finding, with the analysis, the options and a recommendation, and collects the findings in Appendix F with identifiers of the form S8-DR-nn. Several of them are shared with other volumes of the series and are cross-referenced there.

One feature of EOSAT-1's radio shapes the whole book: its link is very strong. Every rung closes at the 5° elevation mask with 26.0 dB (HIGH rung, Troll) to 52.0 dB (SAFE rung, Inuvik) of margin as configured, and the uplink with 39.7 dB. The corrections the book proposes (a smaller Reed–Solomon coding gain, the diplexer loss, a power cap for the regulator) take the worst case to about 10 dB, still a comfortable link. A link this comfortable moves the design questions away from closing the budget and towards bandwidth, power, heat, coverage, compatibility and licensing, and that is where the book spends most of its pages. It also means that the margin can become a liability: Chapter 15 shows that at nominal power the downlink exceeds the international power flux-density limit at the Earth's surface.

### Numbers and figures

Every computed number in the book comes from a Python script in the volume's `analysis/` folder, which reads the simulator configuration read-only, and every number is recorded with its inputs and an independent check in the volume's number files. A reviewer can rerun the scripts and get the same digits. Every plot and schematic is drawn by its own script in `figures/scripts/`. Values that are assumptions rather than calculations are labelled as such in the number files and, in plain words, in the text.

### Sources

The book cites open sources wherever one exists: CCSDS Blue and Green Books, ECSS standards (free after registration), ITU Radio Regulations and ITU-R Recommendations, NASA and JPL reports, open conference papers and open-source software documentation. Each reference was looked up and confirmed with its title, identifier and date; the list, with the date of each check and what it supports, is the volume's SOURCES.md. Paywalled textbooks appear only as further reading, and no content, table or figure is drawn from them. Hardware is named only where a public datasheet or product page exists, and naming a product implies no endorsement.

### Conventions

SI units and British/Canadian spelling are used throughout, with ECSS terminology and the NASA equivalent given once. Decibel units follow Appendix A. Configuration keys (such as `dl_freq_mhz`) and file names (such as `ttc.yaml`) are printed in a fixed-width face and refer to the EOSAT-1 configuration in `sim/configs/eosat1/`. Telecommands and telemetry follow the PUS-C notation of O1. Elevations are measured from the station's horizon; "5°" without qualification is the network's elevation mask. Margins are at the NOMINAL 2.0 W power-amplifier level unless stated otherwise.

# Using This Book with the C2O Tools

The series pairs its volumes with small open-source engineering tools in the C2O repository (`tools/`, MIT licence), each a Python package with a command-line interface, YAML inputs and tests that reproduce published benchmark cases. S8 proposed three tools in its TOOLS.md:

- **`rflink`**, a spacecraft-side link and frequency-plan calculator: uplink and downlink budgets against elevation or a pass, Doppler and Doppler rate, coherent turnaround frequencies, occupied bandwidth after coding, and margin statistics;
- **`antpat`**, an antenna pattern and accommodation calculator: analytic patterns of dipoles, monopoles, turnstiles, patches, helices and arrays, superposition of several antennas on a body, and coverage statistics over attitude;
- **`spurscan`**, a frequency-collision and EMC screen: every harmonic and intermodulation product of the on-board emitters that falls inside a receiver passband, with an estimated level.

At the time of this edition none of the three has been built; the series tool map lists every C2O tool as planned. The worked examples were therefore computed with the volume's own scripts, which do the same calculations in a few hundred lines each, and Appendix C runs the benchmark cases each tool will have to pass, so that the tools' test suites already exist when the tools are written. When a tool is released, the next edition will replace the corresponding script calls in the worked examples with the tool's command line and leave the numbers unchanged, which is itself a test of the tool.

The book also uses software that already exists. The EOSAT-1 simulator's link model (`ttc_basic.py`) and its link-budget tool (`sim/tools/link_budget_ladder.py`) are run as independent cross-checks, never imported: the book's margins agree with the simulator's to 0.05 dB. Its RF package (`smo_rfsim`) supplies reference CCSDS encoders, modulators and a SigMF IQ recorder used in Chapters 4, 5 and 14. For full-wave and method-of-moments antenna analysis the book points to openEMS and NEC, for S-parameter cascades to scikit-rf, and for decoding the UHF beacon to gr-satellites; O2's receiver tool, satlink-rx, is referred to where the ground side takes over.

To reproduce the book's numbers, check out the repository, install Python 3.11 or later with numpy, scipy, matplotlib, PyYAML and sgp4, and run any script in `books/S8-spacecraft-communications/analysis/` from the repository root. Each script prints its results with the checks it performs and writes a JSON file; the figure scripts in `figures/scripts/` read those files and write the PNG figures to `figures/out/`.

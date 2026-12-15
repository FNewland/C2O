---
title: "On-board Computers: Hardware and FPGAs — An Open Textbook for Small Spacecraft"
authors: "Franz Newland"
version: "OER edition 1.0 draft — 2026"
licence: "CC BY 4.0"
language: en
toc: true
---

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on the computing hardware of a small spacecraft: the on-board computer (OBC) board with its processor, memories, buses and clock, the field-programmable gate arrays (FPGAs) beside it, and the measures that keep all of them working in the radiation of low Earth orbit. It teaches a reader to specify that hardware, design it, analyse it, build it, verify it and hand it over to the people who will program and fly it.

It is written for final-year undergraduates, graduate students and early-career engineers who have met spacecraft design and basic digital electronics and now want to do the work of an avionics hardware engineer. Experience of hardware description languages is not assumed; Chapter 12 starts from a counter.

It is volume S6 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, sizes an OBC and its storage at concept level; this book replaces those parametric figures with a design. It ends where the hardware is handed to volume S7, *Flight Software*, which owns the operating system, the software architecture and software fault management, and to volume O1, *Spacecraft Mission Operations*, which flies the spacecraft. Other volumes are referred to by number and title where their subject touches the OBC: D3, *Space Environment*, for the radiation environment; D4, *Product Assurance and Reliability*, for parts, derating and reliability methods; S2, *Spacecraft Thermal Control*, for board temperatures; V1, *Assembly, Integration and Test*, for system-level test.

**Part I — The computer and its parts (Chapters 1–6)** places the OBC in the spacecraft and traces its requirements (Chapter 1), compares architectures and redundancy schemes (Chapter 2), chooses a processor (Chapter 3), opens the board: reset, boot chain and watchdog (Chapter 4), covers memories and error-correcting codes (Chapter 5) and the buses that join the OBC to the rest of the spacecraft (Chapter 6).

**Part II — Surviving space and keeping time (Chapters 7–9)** derives dose and single-event rates for EOSAT-1's orbit (Chapter 7), the mitigation that the hardware applies, from EDAC and scrubbing to latch-up protection and the fault-management ladder (Chapter 8), and the clocks and time codes the spacecraft keeps (Chapter 9).

**Part III — FPGAs (Chapters 10–12)** describes FPGA technology and the choice between software, FPGA and ASIC (Chapter 10), the design of FPGAs that survive radiation (Chapter 11), and the open-source toolchain that takes four small EOSAT-1 designs from HDL to a configured device (Chapter 12).

**Part IV — Building and proving the hardware (Chapters 13–14)** covers board design for space: parts, derating, thermal paths, layout, EMC and reliability prediction (Chapter 13), then verification from bring-up to acceptance, hardware-in-the-loop testing with fault injection, and the handover package (Chapter 14).

**Appendices** give the EOSAT-1 OBDH data sheet generated from the simulator configuration (Appendix A), a reference for the codes and checks used in the book with test vectors (Appendix B), the validation cases for the C2O tools (Appendix C), a glossary with ECSS terms and their NASA equivalents (Appendix D), and the register of design-review findings (Appendix E).

Every chapter opens with a short introduction and learning objectives and closes with a summary and problems with numerical answers. Each chapter works at least one example on EOSAT-1 in the same format: inputs with their sources, method, result with units, and an independent sanity check.

### The flight example: EOSAT-1

One spacecraft carries the book. EOSAT-1 is a 6U Earth-observation CubeSat, 12.0 kg dry and 12.378 kg wet, in a Sun-synchronous orbit at 513 km and 97.39°, carrying an ocean-colour imager, with a three-year design life that sets the sizing cases and a two-year active phase. It is flown on the open-source simulator and mission control system written by the author, whose configuration defines every EOSAT-1 value this book uses.

Its data handling subsystem is a cold-redundant pair of on-board computers, OBC-A and OBC-B, each with a LEON3-FT processor at 80 MHz, 256 MB of EDAC-protected RAM and 2 GB of flash, on an unswitchable power line, with a hardware watchdog and a dual CAN bus to every other subsystem (manual 04 of the simulator). The configuration describes the computer's behaviour: its modes, watchdog, clock, memory map, telemetry and failure modes. It does not name the parts. Where the book needs a real part it names an openly documented one and marks it [EXTENSION]: the processor is a Frontgrade Gaisler GR712RC run on one core at 80 MHz, the payload interface uses a flash-based radiation-tolerant FPGA of the Microchip RTG4 class, and the laboratory designs target a Lattice iCE40 board, which is not a flight part. The extensions are listed in the volume's `EOSAT1_EXTENSIONS.md` and in Appendix A, and await the author's ruling.

### Numbers, findings and inconsistencies

Every computed number in the book (a margin, a rate, a temperature, a resource count, a reliability) is produced by a Python script in the volume's `analysis/` folder, and the text quotes the script's output. Each number is recorded with its inputs and an independent check (a limiting case, a second method, a published benchmark or a run of the simulator) in the volume's number logs. Inputs are labelled as configuration values, manual values, extensions or assumptions; an assumption is stated in plain words in the text and marked `[ASSUMPTION]`.

Where an analysis exposes a problem in the EOSAT-1 baseline, the book does not change the baseline. It presents the problem as a design-review finding with an identifier S6-DR-nn, its options and its analysis, and leaves the decision to the author. Twenty-three findings are collected in Appendix E. They range from documentation mismatches to behaviour of the integrated simulator that a flight team would want changed: a single CAN bus failure ends in a spacecraft emergency instead of a switch to the other bus (S6-DR-02), the watchdog is held in safe mode (S6-DR-07), and after a reset in the application the simulator waits for the ground instead of booting the application itself (S6-DR-20).

Three places where the configuration and the manuals disagree are kept apart as inconsistencies I1 to I3 and used as the series baseline directs: the configuration's 12 ppm clock drift (manual 04 says less than 1 ms per day), the configuration's 30 s watchdog (manual 04 says 10 s), and both reset-counting mechanisms explained.

### Conventions

The book uses SI units and UK spelling, ECSS terminology with the NASA equivalent given once, and the ECSS Packet Utilisation Standard's notation for telecommands and telemetry. Parameter names (`obdh.reboot_count`), parameter identifiers (0x030A), command mnemonics (`OBC_BOOT_APP`) and file names (`subsystems/obdh.yaml`) are EOSAT-1 identifiers printed in a fixed-width face. Sources are cited in square brackets with a key, such as [GR712RC], resolved in the volume's `SOURCES.md`; a line *[Source: …]* follows a paragraph, table or figure that rests on one source.

# Using This Book with the C2O Tools

The book's numbers come from scripts a reader can run. They need Python 3.11 or later with `numpy`, `scipy`, `matplotlib` and `pyyaml`, and the repository [https://github.com/FNewland/C2O](https://github.com/FNewland/C2O), which holds the simulator (`sim/`), the C2O engineering tools (`tools/`) and the books (`books/`).

**The EOSAT-1 simulator.** Several chapters (2, 4, 13 and 14 among them) drive the simulator headless from their analysis scripts: the OBC model (`sim/packages/smo-simulator/src/smo_simulator/models/obdh_basic.py`), its failure catalogue, the FDIR rules and the PUS memory services. Chapter 14's fault-injection campaign, `analysis/ch14_injection_campaign.py`, restores a saved spacecraft state before each case and records every parameter, so it reproduces exactly. The simulator is published under the GNU GPL v3.0; the book's scripts call it as a separate program and read its configuration as data.

**`tools/testlevels`.** Chapter 14 takes the OBC's protoflight vibration and thermal-vacuum levels from this C2O tool (MIT licence), which also serves volumes S1, S2 and V1, so the volumes agree on EOSAT-1's test levels. Its benchmark cases are in Appendix C.

**The open FPGA flow.** Chapter 12 uses free tools only: GHDL, Icarus Verilog and Verilator to simulate, cocotb for Python testbenches, Yosys to synthesise, nextpnr to place and route, IceStorm to write bitstreams and SymbiYosys with an SMT solver to prove properties. On a Debian or Ubuntu system the simulators install from the distribution (`apt install ghdl iverilog verilator`); Yosys, nextpnr, IceStorm and SymbiYosys install as Python packages in their WebAssembly builds (`pip install yowasp-yosys yowasp-nextpnr-ice40 cocotb z3-solver`), which is how the chapter's results were produced. `analysis/ch12_fpga_flow.py` runs the whole flow on the HDL in `analysis/hdl_ch12/` and records the tool versions with its results.

**Tools still to be built.** The C2O tool map assigns the FPGA flow and its upset budget to tool T17 `fpga_flow`, owned by this volume, and the radiation environment to D3's T10 `radenv`. Until they exist, the volume's scripts compute those numbers directly, and Appendix C lists the cases each tool must reproduce when it is built.

**Rerunning everything.** Each script in `analysis/` runs on its own and writes a results file that the text quotes; the figure scripts in `figures/scripts/` read those files and draw the figures at 200 dpi. A reader who changes a configuration value or an assumption and reruns the scripts sees which numbers in the book move.

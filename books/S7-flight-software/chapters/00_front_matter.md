---
title: "Flight Software — Processor and FPGA: An Open Textbook on the On-Board Software and Logic of a Small Spacecraft"
authors: "Franz Newland"
version: "OER edition 1.0 — draft, December 2026"
licence: "CC BY 4.0"
language: en
toc: true
---

# Flight Software: Processor and FPGA

**An Open Textbook on the On-Board Software and Logic of a Small Spacecraft**

Franz Newland

Volume S7 of the open space book series

Licensed under the Creative Commons Attribution 4.0 International Licence (CC BY 4.0)

Draft edition, December 2026

---

# Notice

<!-- legal-notice:v1 -->
Notice. This material is provided for education. Its statements about law, licensing, spectrum, export control and other regulatory matters give the author's understanding on the date of writing. They are not legal advice, they are not guaranteed to be correct or current, and no legal or export-control office has reviewed them. Before acting on any of them, read the current text of the law or procedure and confirm with the authority concerned.
<!-- /legal-notice:v1 -->

# How to Use This Book

This is an open textbook on the software and programmable logic that run a small spacecraft: the on-board software (OBSW) on its processor and the functions placed in an FPGA beside it. It shows how to take the on-board software requirements of a mission, choose an architecture, an operating system and a framework, implement the services that the ground uses to command and monitor the spacecraft, put the link-layer functions into logic, show by analysis and test that both meet their requirements, keep them safe and secure, and hand over a system that operators can patch in flight.

It is written for final-year undergraduates, graduate students and early-career engineers who know basic spacecraft design and want to do the work of a flight-software engineer. Readers should be able to program in C and Python and read a state machine. No hardware description language is assumed; Chapter 12 teaches enough VHDL to read and write the designs in the book.

It is volume S7 of the open space book series. Volume D1, *Concurrent Spacecraft Design*, takes a mission from need to a reviewed design and treats on-board data handling and FDIR at the level a concept study needs. Volume O1, *Spacecraft Mission Operations*, describes how the software is seen and used from the operations centre: packets and services, procedures, on-board automation and the contingency cards that recover from its failures. This book sits between them. It takes D1's budgets and FDIR hierarchy as given and shows how they are built; it takes O1's operator's view of every service and explains the implementer's reasons behind what operators see.

### How the book is organised

**Part I — Foundations (Chapters 1–3)** sets out what flight software must do and where its requirements come from (Chapter 1), the ECSS and NASA processes that make software trustworthy and how a small team tailors them (Chapter 2), and the real-time theory that makes a schedule provable: task models, rate-monotonic analysis, response-time analysis, priority inversion and watchdogs (Chapter 3).

**Part II — Architecture and platforms (Chapters 4–5)** covers operating systems, the cFS and F Prime frameworks, the boot chain, and drivers for purchased units with their protocol families, class interfaces and CSP (Chapter 4), and the space link as the software sees it: packets, PUS-C headers, TM and TC frames, COP-1 and the coding layers (Chapter 5).

**Part III — Services (Chapters 6–11)** implements the functions of a PUS-based on-board software, one per chapter: commanding, telemetry and the database (Chapter 6); on-board time (Chapter 7); on-board autonomy through monitoring, event-action and on-board control procedures (Chapter 8); FDIR (Chapter 9); storage, files and memory (Chapter 10); and maintenance in flight (Chapter 11).

**Part IV — Programmable logic (Chapters 12–13)** moves link-layer and watchdog functions into an FPGA, teaches synchronous HDL design (Chapter 12), and verifies the designs by simulation, coverage, formal proof and timing analysis, with radiation mitigation (Chapter 13).

**Part V — Assurance (Chapters 14–16)** shows how software is made fault-tolerant and safe (Chapter 14), verified and validated with the simulator as the spacecraft (Chapter 15), and protected against hostile commanding (Chapter 16).

**Appendices** give the EOSAT-1 PUS-C service reference generated from the simulator configuration (A), a field-by-field CCSDS reference (B), the validation cases of the tools (C), a glossary with ECSS and NASA terms (D), six laboratory exercises with F Prime and cFS (E), and the register of design-review findings raised in the book (F).

Read Part I first. Parts II to V can then be read in any order, though Part III assumes Chapter 5's packets and frames, Part IV assumes Chapter 5's coding layers, and Chapter 15 draws on every chapter before it. Every chapter opens with learning outcomes and closes with a summary, problems with answers or answer outlines, and references. Most problems need a calculator or a short script; some ask you to run the simulator, the VHDL testbenches or one of the frameworks.

### The flight example: EOSAT-1

One spacecraft carries the book, as it carries every volume of the series. EOSAT-1 is a 6U Earth-observation CubeSat with an ocean-colour imager, a dry mass of 12.0 kg and a wet mass of 12.378 kg, flying a Sun-synchronous orbit at 513 km and 97.39° inclination for a design life of three years. Its on-board data handling is built around two cold-redundant on-board computers, each with a LEON3FT processor at 80 MHz running RTEMS, 256 MB of EDAC-protected RAM and 2 GB of EDAC-protected flash, connected to the subsystems by a dual CAN bus. Two programs run on it: a boot loader that starts after every reset, emits a beacon from its own application process identifier (APID 2) and accepts a restricted set of commands, and the application software (APID 1), which the ground reaches through 220 telecommands in 14 PUS services, 120 of them service 8 functions, with service 1 reporting on every command. Its S-band downlink has three rungs, 1, 16 and 128 kbit/s, and its uplink runs at 4 kbit/s.

The processor's identity (a GR712RC-class dual-core LEON3FT) and the companion FPGA that performs EOSAT-1's TM channel coding, TC decoding and independent watchdog are extensions this volume adds to the configuration, marked [EXTENSION] where first used and listed in the volume's extensions file; the series editor keeps them consistent with S6, *On-board Computers and FPGAs*, which owns the hardware. EOSAT-1's units are generic, with no vendor's command set behind them; Chapter 4 therefore steps outside the flight example when it treats drivers for purchased units. A second, buildable example built with GenCube is planned.

EOSAT-1's on-board software is modelled in the open-source simulator and mission control system written by the author (`sim/` in the book's repository). The simulator stands in for the flight software throughout: its service dispatcher, OBCP engine, FDIR, memory map, stores and link layers are the executable reference that each chapter reads, measures and extends. Reading real code has a consequence a textbook built on invented examples does not have: the analysis finds real problems. Where it does, the chapter presents the problem as a design-review finding, with the analysis behind it and the options for resolving it, and Appendix F collects all thirty-one of them, with identifiers S7-DR-01 to S7-DR-31. None of them is fixed in the text, and this volume changes nothing in the simulator; a reader can rerun every analysis against the same configuration and reach the same finding.

### Numbers

Every EOSAT-1 number in this book comes from the simulator configuration frozen for this edition (`sim/configs/eosat1/`), from the series baseline that fixes values several volumes share, or from a computation on them. Every computed number is produced by a script in the volume's `analysis/` folder and recorded with its inputs and an independent check (a limiting case, a second method, a dimensional check or a published benchmark) in the volume's number log. Assumed values are labelled as assumptions where they are used. Source lines under tables and figures name the script or configuration file a value comes from.

Three inconsistencies between the configuration and its own manuals are worth knowing before you start, because several chapters meet them: the watchdog timeout is 30 s in the configuration and 10 s in the OBDH manual; the clock drift is 12 ppm (about 1 s per day) in the configuration and "less than 1 ms/day" in the manual; and the housekeeping generation rate is 1 759.4 bit/s when computed from the housekeeping structures, against 1 378.5 bit/s in two configuration comments. The book uses the configuration values and says so where it matters. The single-event upset rate hard-coded in the simulator (12.96 per day) is treated as a training acceleration, so that students see the counter move during a session; analyses use an estimated flight rate of one per day over the 256 MB of RAM until D3, *Space Environment*, publishes the definitive figure.

### Connections to the other volumes

The book refers to other volumes of the series by number and title only. The main interfaces are:

- **D1**, *Concurrent Spacecraft Design*: the OBDH sizing, the flight-software function list and the FDIR hierarchy that this book develops in depth.
- **D2**, *Space Systems Engineering*: the life-cycle reviews, requirements and configuration management processes that Chapter 2 tailors for software.
- **D3**, *Space Environment*: the radiation environment and single-event rates that Chapters 10 and 13 use.
- **D4**, *Product Assurance and Reliability*: FMECA and dependability, which Chapters 9 and 14 apply to software.
- **S2**, *Spacecraft Thermal Control*; **S3**, *Spacecraft Power Systems*; **S4**, *Attitude Determination and Control*; **S5**, *Orbit Determination, Control and Propulsion*: the control laws, thresholds and sequences whose implementation, scheduling and FDIR this book designs.
- **S6**, *On-board Computers and FPGAs*: the processor, memory, FPGA device and board; this book owns the software, the HDL design and its verification.
- **S8**, *Spacecraft Communications*: the rate ladder and coding choices whose packet and frame layers this book implements in software and logic.
- **V1**, *Assembly, Integration and Test*: the flatsat and hardware-in-the-loop facilities on which the software qualification tests of Chapter 15 run.
- **O1**, *Spacecraft Mission Operations*, and **O2**, *Signals from Orbit*: the operator's view of every service, and the ground-side decoders that must match the on-board encoders.
- **L1**, *Space Law, Licensing and Export*: export control of cryptography and FPGA designs (Chapter 16).

# Using This Book with the C2O Tools

The book's repository, C2O, holds three kinds of software that the chapters use.

**The EOSAT-1 simulator and mission control system** (`sim/`, GPL-3.0). This is the spacecraft and the ground segment. Start it with `./start.sh` from `sim/`; the mission control system opens in a browser. The simulator's on-board models stand in for EOSAT-1's flight software: the service dispatcher (`smo_simulator/service_dispatch.py`), the OBCP engine, FDIR, the OBDH model with its boot loader, watchdog and clock, the memory map and stores, and the CCSDS link layers in `smo_rfsim/ccsds/`. Its configuration in `configs/eosat1/` is the authoritative description of EOSAT-1: telecommand catalogue, telemetry and housekeeping structures, monitoring definitions, event-action rules, OBCPs, memory map and subsystem parameters. Chapters read these files directly, and Appendix A is generated from them. The simulator's test suite (`sim/tests/`, 358 test files) is itself a worked example in Chapter 15.

**The volume's analysis scripts and HDL** (`books/S7-flight-software/analysis/`, CC BY 4.0 with the book). Every computed number comes from a Python script there, and the VHDL designs of Chapters 12 and 13 come with self-checking testbenches that run under the open-source simulator GHDL. A reader who wants to see how a number was obtained, or to change an input and see what follows, runs the script.

**The C2O engineering tools** (`tools/`, MIT). The volume planned four tools: `linkbudget-fsw` for packet, frame and uplink budgets; `rtsched` for schedulability analysis; `hdlkit` for VHDL reference designs with open-tool verification; and `fswlab`, a software-in-the-loop harness that runs an open framework against the simulator. The series tool map has since grouped the flight-software helpers into one planned package (T18, `fsw_kit`) and the FPGA flow into a package owned by S6 (T17, `fpga_flow`). None of them is built for this edition. The chapters therefore compute with the volume's own scripts, which reproduce every benchmark case the tools will have to pass (Appendix C), and the laboratory exercises of Appendix E have students build the minimal part of `fswlab` themselves.

**Open frameworks and tools used.** NASA's cFS (bundle v7.0.1) and JPL's F Prime (v4 series, as read in December 2026), both under Apache-2.0, for the laboratory exercises; RTEMS as EOSAT-1's declared operating system; GHDL, cocotb, SymbiYosys and Verilator for HDL simulation, testing, formal checking and lint. Each is cited where it is used.

### Conventions

The book uses SI units and British spelling. Telecommands and telemetry reports of the ECSS packet utilisation standard are written TC[service, subtype] and TM[service, subtype], as in O1; service numbers alone are written S1, S3 and so on. Parameter names (such as `obdh.cpu_load`) and command mnemonics (such as `OBC_BOOT_APP`) are EOSAT-1 identifiers, printed in a monospaced face and not translated. Hexadecimal values are written `0x…`; binary field values in quotes, `0010`. Octets are eight-bit bytes, and bit 0 of a CCSDS field is the first transmitted, most significant bit. ECSS terms are used throughout, with the NASA equivalent given at first use and in the glossary (Appendix D): on-board software for flight software, FDIR for fault management, category for software class. Source keys in square brackets, such as [ECSS-E-40] or [CCSDS-231], refer to the verified reference list of the volume; each chapter's reference section lists the keys it cites. Extensions to the EOSAT-1 configuration are marked [EXTENSION] and assumptions are stated as such where they are used. Design-review findings carry identifiers of the form S7-DR-nn and are listed in Appendix F; findings of other volumes are cited with their volume prefix, for example S3-DR-07.

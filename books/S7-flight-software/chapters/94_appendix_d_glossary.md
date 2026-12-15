# Appendix D — Glossary

Terms are given as this volume uses them, with the ECSS term first and the NASA or common equivalent where it differs. Abbreviations used once in a single chapter are expanded there and not repeated here. Chapter references point to where the term is treated in depth.

**Table D.1** — Glossary of terms and abbreviations.

| Term | Meaning | NASA or common equivalent |
|---|---|---|
| Acceptance review (AR) | Review at which the customer accepts the software for use (ECSS-E-ST-40C Rev.1). Ch. 2, 15 | Operational readiness or acceptance; no exact NASA software equivalent |
| Acceptance test (S1) | The on-board checks a telecommand passes before it is executed: length, CRC, APID, service, subtype, arguments, state. Ch. 6 | Command validation |
| AOS | Advanced Orbiting Systems space data link protocol (CCSDS 732.0-B), used for high-rate payload downlink. Ch. 5 | — |
| APID | Application process identifier: the 11-bit address of a packet's source or destination process. EOSAT-1: 1 application, 2 boot loader. Ch. 5, App. B | — |
| ASM | Attached sync marker, `0x1ACFFC1D`, placed before each TM codeblock. Ch. 5, 12 | Frame sync pattern |
| Assertion | A check in code of a condition that must always hold, with a defined flight recovery action. Ch. 14 | — |
| BCH code | The (63,56) modified Bose–Chaudhuri–Hocquenghem code of TC codeblocks. Ch. 5, 12, 13 | — |
| Boot loader | The small program in protected memory that starts after every reset, accepts a restricted command set and boots the application. Ch. 4 | Boot ROM / safe-mode software |
| Category (software criticality) | ECSS-Q-ST-80C class A to D, assigned by the consequence of failure, that sets the rigour of development and verification. Ch. 2 | Software class (NPR 7150.2D) plus safety-critical determination (NASA-STD-8739.8B) |
| CADU | Channel access data unit: ASM plus codeblock; 1 279 octets on EOSAT-1. Ch. 5 | — |
| CANopen | A higher-layer protocol for CAN in which each node exposes an object dictionary, read and written through service data objects (SDOs) and reported cyclically through process data objects (PDOs). ECSS-E-ST-50-15C offers a layer based on it. Not part of the EOSAT-1 baseline; an optional extension in Ch. 4 | — |
| CDC | Clock-domain crossing: a signal passing between logic driven by different clocks. Ch. 12 | — |
| CDR | Critical design review. Ch. 2 | CDR |
| cFS | NASA's core Flight System framework: cFE, OSAL, PSP and applications. Ch. 4, App. E | — |
| CLCW | Communications link control word: the 32-bit FARM-1 status report carried in the TM operational control field. Ch. 5, App. B | — |
| CLTU | Communications link transmission unit: start sequence, BCH codeblocks, tail sequence. Ch. 5, App. B | — |
| cocotb | Python library for writing HDL testbenches as coroutines. Ch. 13 | — |
| Configuration item | An element under configuration control: code, database, build, document. Ch. 2 | — |
| COP-1 | Communications operation procedure 1: FOP-1 on the ground and FARM-1 on board, giving reliable, ordered TC delivery. Ch. 5, 11 | — |
| Coverage, code | Fraction of statements, decisions or conditions of the code exercised by tests. Ch. 13, 15 | Structural coverage |
| Coverage, functional | Fraction of the scenarios of a declared coverage model exercised by tests. Ch. 13 | — |
| CSP | CubeSat Space Protocol: a small network layer of addressed nodes and ports spoken by many purchased CubeSat units, with the open implementation libcsp. Ch. 4 | — |
| CUC | CCSDS unsegmented time code: EOSAT-1 uses 4 coarse and 2 fine octets from J2000. Ch. 7, App. B | — |
| Design-review finding | A problem in the EOSAT-1 baseline found by this volume's analysis, presented with options; identifier S7-DR-nn. App. F | Review item discrepancy (RID) |
| EDAC | Error detection and correction: a code on memory words that corrects single-bit and detects double-bit errors. Ch. 10, 13 | ECC |
| Error | The part of a system's state that is wrong because a fault was activated. Ch. 14 | — |
| Event (S5) | An on-board report of a discrete occurrence, with an identifier and severity. Ch. 6 | Event message |
| Event-action (S19) | An on-board rule that executes a telecommand when an event occurs. Ch. 8 | Stored command trigger |
| F Prime (F´) | JPL's component-based flight software framework. Ch. 4, App. E | — |
| Failure | An event in which delivered service deviates from the specification. Ch. 14 | — |
| FARM-1 | Frame acceptance and reporting mechanism, the on-board half of COP-1. Ch. 5 | — |
| Fault | The cause of an error: a defect in code, data or specification, or a hardware fault. Ch. 14 | — |
| FDIR | Failure detection, isolation and recovery. Ch. 9 | Fault management (FM) |
| FECF | Frame error control field: CRC-16 at the end of a transfer frame. Ch. 5 | — |
| FHP | First header pointer: position of the first packet header in a TM frame's data field. Ch. 5 | — |
| Flatsat | A bench layout of engineering-model units and simulators for integration and HIL testing. Ch. 15 | Testbed |
| FMECA | Failure modes, effects and criticality analysis (ECSS-Q-ST-30-02C); software FMECA per ECSS-Q-HB-80-03A. Ch. 9 | FMEA |
| FOP-1 | Frame operation procedure, the ground half of COP-1. Ch. 5 | — |
| FPGA | Field-programmable gate array; on EOSAT-1 a flash-based companion device (extension E-1). Ch. 12, 13 | — |
| GHDL | Open-source VHDL simulator. Ch. 12, 13 | — |
| HIL | Hardware-in-the-loop testing: flight binary on flight-like hardware in a simulated environment. Ch. 15 | — |
| Housekeeping (S3) | Periodic telemetry of on-board parameters, organised in structures identified by SID. Ch. 6 | Engineering telemetry |
| ISVV | Independent software verification and validation (ECSS). Ch. 15 | IV&V |
| k-induction | Formal proof method: a property holding in $k$ consecutive states implies it in the next; with a base case it proves the property for all time. Ch. 13 | — |
| MAC | Message authentication code, carried in the SDLS security trailer. Ch. 16 | — |
| MC/DC | Modified condition/decision coverage: each condition shown to affect its decision's outcome independently. Ch. 15 | — |
| MEM_LOAD, MEM_DUMP, MEM_CHECK | TC[6,2], TC[6,5] and TC[6,9]: load, dump and checksum memory. Ch. 10, 11 | Memory load, dump, compare |
| OBC | On-board computer; EOSAT-1 has two, cold-redundant. Ch. 1, 4 | Flight computer, C&DH |
| OBCP | On-board control procedure (ECSS-E-ST-70-01C), run by S18. Ch. 8 | Stored sequence, onboard script |
| OBSW | On-board software. Ch. 1 | Flight software (FSW) |
| OCF | Operational control field of a TM frame, carrying the CLCW. Ch. 5 | — |
| OSAL | Operating system abstraction layer of cFS. Ch. 4 | — |
| Packet store (S15) | An on-board buffer of telemetry packets for later downlink. Ch. 10 | Recorder partition |
| PDO, SDO | Process data object and service data object: the cyclic and the request-and-response data transfers of CANopen. Ch. 4 | — |
| PDR | Preliminary design review. Ch. 2 | PDR |
| PIL | Processor-in-the-loop testing: flight binary on an emulated target processor. Ch. 15 | — |
| Plausibility check | A check that a derived value is physically possible before it is used or acted on. Ch. 14 | Reasonableness check |
| Priority inheritance | A protocol that raises a task holding a resource to the priority of the highest task waiting for it. Ch. 3 | — |
| PUS-C | The ECSS packet utilisation standard, ECSS-E-ST-70-41C. Ch. 6 | — |
| QR | Qualification review. Ch. 2, 15 | — |
| Rate group | A set of functions executed together at one period. Ch. 3 | — |
| Recovery block | A fault-tolerance structure: checkpoint, primary, acceptance test, alternates. Ch. 14 | — |
| Response-time analysis (RTA) | Exact schedulability test for fixed-priority tasks. Ch. 3 | — |
| RS(255,223) | Reed–Solomon code of TM channel coding. Ch. 5, 12 | — |
| RTEMS | Real-time executive for multiprocessor systems, EOSAT-1's declared operating system. Ch. 3, 4 | — |
| Safe mode | The spacecraft configuration that preserves power, thermal balance and communication until the ground intervenes. Ch. 9 | Safe hold |
| Scrubbing | Periodic rewriting of memory or configuration from a trusted or corrected copy. Ch. 10, 13 | — |
| SDLS | Space Data Link Security protocol (CCSDS 355.0-B-2). Ch. 16 | — |
| Security association (SA) | The managed set of algorithm, key, field lengths and anti-replay window bound to one virtual channel. Ch. 16 | — |
| SEU | Single-event upset: a bit flip caused by an ionising particle. Ch. 10, 13 | — |
| SID | Structure identifier of a housekeeping report. Ch. 6 | — |
| SIL | Software-in-the-loop testing: flight software on a host in a simulated environment. Ch. 15 | — |
| Software validation facility | The environment in which software is validated, usually a simulator (ECSS-E-ST-40-07C Rev.1). Ch. 15 | Software test bed |
| SPI | Security parameter index: selects the SDLS security association. Ch. 16 | — |
| SRR | System requirements review. Ch. 2 | SRR |
| Static timing analysis (STA) | Analysis of every register-to-register path of a netlist against the clock period. Ch. 13 | — |
| TC[s,st] / TM[s,st] | Telecommand or telemetry packet of PUS service s, subtype st. Ch. 6 | — |
| TMR | Triple modular redundancy: three copies and a majority voter. Ch. 13 | — |
| Validation | Confirmation that the software meets its specification and requirements baseline in its intended environment. Ch. 15 | Validation |
| Verification | Confirmation, activity by activity, that each product meets the requirements placed on it. Ch. 15 | Verification |
| Virtual channel (VC) | A logical channel within a physical link, identified in the frame header. EOSAT-1 TM: VC0 real time, VC1 playback, VC7 idle. Ch. 5 | — |
| Watchdog | A timer that resets the processor unless software services it in time; EOSAT-1 has a software-serviced 30 s watchdog and a proposed 60 s FPGA watchdog. Ch. 3, 9, 12, 13 | — |
| Unit description | A data record of a purchased unit's command and telemetry protocol (transport, framing, codes, layouts, timing, transaction patterns) from which a device manager, housekeeping definitions, ground database entries and a simulator stub are generated. Ch. 4, 15 | Electronic data sheet (CCSDS SOIS) |
| XTCE | XML Telemetric and Command Exchange (OMG XTCE; the EOSAT-1 generator writes the version 1.2 schema, and version 1.3 of July 2025 is the current OMG version): the database format from which flight tables and ground definitions are generated. Ch. 6 | — |

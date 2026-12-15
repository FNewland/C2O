# Appendix D — Glossary and acronyms

Terms follow ECSS usage; where NASA practice uses a different word for the same thing, it is given once in brackets. Chapter numbers point to where a term is introduced or used most.

## D.1 Terms

**Acceptance test.** Test of a flight unit at flight levels to show it is free of workmanship defects (Ch 14). [NASA: acceptance test.]

**Adapter board.** A board in a stack that passes a backbone profile's core pins, isolates the rest and moves a bought board's buses and supply onto the core; it carries no inhibit function (Ch 14).

**Allan deviation.** Measure of an oscillator's frequency stability against averaging time (Ch 9).

**Antifuse FPGA.** FPGA programmed once by forming permanent connections; immune to configuration upsets (Ch 10).

**Backbone profile.** A short list of stack-connector pins with fixed functions and limits that every board in a stack meets, as delivered or through an adapter (Ch 6).

**Bit stuffing.** Insertion of a complementary bit after five equal bits on CAN, to keep the receivers synchronised; lengthens frames (Ch 6).

**Bitstream.** The binary file that configures an FPGA (Ch 12).

**Boot loader.** Minimal software in write-protected memory that starts after reset, checks and starts the application image, and keeps the spacecraft commandable (Ch 4).

**Cold redundancy.** A spare unit kept unpowered until switched in (Ch 2). [NASA: cold standby.]

**Configuration memory.** The cells that hold an FPGA's configuration; in SRAM FPGAs they can be upset by radiation (Ch 10, 11).

**Cross section.** Ratio of single-event counts to particle fluence, in cm² per device or per bit (Ch 7, 14).

**CSP.** CubeSat Space Protocol: a small network layer with node addresses and ports, used by several makers' units over CAN and I²C (Ch 6).

**Derating.** Operating a part below its ratings by a stated fraction (Ch 13).

**Design-review finding.** A problem in the EOSAT-1 baseline exposed by analysis, presented with options and recorded with an identifier of the form S6-DR-nn (Appendix E).

**Displacement damage.** Lattice damage by particles that degrades minority-carrier devices (Ch 7).

**EDAC.** Error detection and correction: hardware that adds check bits to stored words and corrects or flags errors on reading (Ch 5).

**Engineering model (EM).** A functionally representative unit used for development and functional verification; it is not flown (Ch 14).

**Essential bit.** A configuration bit whose upset can change a design's function (Ch 11).

**Fault injection.** Deliberate introduction of faults, in simulation or hardware, to test detection and recovery (Ch 12, 14).

**FDIR.** Failure detection, isolation and recovery (Ch 8). [NASA: fault management.]

**Fluence.** Particles per unit area accumulated over an exposure (Ch 7, 14).

**Formal verification.** Proof that a property holds for all input sequences of a design, under stated assumptions (Ch 12).

**Hardware-in-the-loop (HIL).** Test in which real hardware is connected through its electrical interfaces to a real-time simulation of its environment (Ch 14).

**Hot redundancy.** A spare unit powered and running in parallel (Ch 2).

**Junction temperature.** Temperature of a semiconductor die, the quantity on which derating and failure-rate models rest (Ch 13).

**k-induction.** Proof method that checks a property over the first *k* steps and shows it is preserved from any *k* consecutive good steps (Ch 12).

**Latch-up (SEL).** A parasitic thyristor in a CMOS circuit triggered by a particle, drawing high current until power is removed (Ch 7, 8).

**LET.** Linear energy transfer: energy deposited per unit path length, in MeV·cm²/mg (Ch 7).

**Look-up table (LUT).** Small memory in an FPGA that implements any function of its inputs (Ch 10).

**Memory scrubbing.** Periodic reading and correction of every memory word so single errors do not accumulate into double errors (Ch 8, 12).

**Parts count.** Reliability prediction summing generic part failure rates times quality factors (Ch 13).

**Protoflight model (PFM).** A unit tested at protoflight levels (qualification amplitudes, acceptance durations) and then flown (Ch 14). [NASA: protoflight.]

**Qualification.** Demonstration that a design meets its requirements with margin, usually by test on a dedicated model (Ch 14).

**Radiation design margin (RDM).** Ratio of a part's tolerance to the predicted dose or rate at its location (Ch 7).

**Radiation hardness assurance (RHA).** The process that ensures parts meet their radiation requirements in the mission (Ch 7, 13).

**Reed–Solomon code.** Symbol-based error-correcting code; the GR712RC protects SDRAM with a 16-bit variant (Ch 4, 5).

**SEC-DED.** Single-error-correcting, double-error-detecting code, such as the (39,32) extended Hamming code (Ch 5, 12).

**Single-event effect (SEE).** Effect of a single particle: upset (SEU), multiple-bit upset (MBU), transient (SET), functional interrupt (SEFI), latch-up (SEL), burnout (SEB), gate rupture (SEGR) (Ch 7).

**Software-in-the-loop (SIL).** Test of flight software against a model of the spacecraft without flight hardware (Ch 14).

**Synthesis.** Translation of HDL into a netlist of a target's primitives (Ch 12).

**Test-bench board (flatsat motherboard).** A bench board that gives each stack board its own position, with a link and a test point on every pin (Ch 14).

**Total ionising dose (TID).** Cumulative energy deposited by ionisation, in rad(Si) or Gy (Ch 7).

**Triple modular redundancy (TMR).** Three copies of a function with majority voting (Ch 8, 11, 12).

**Verification matrix.** Table assigning each requirement a method, level and pass criterion (Ch 1, 14). [NASA: verification cross-reference matrix.]

**Watchdog.** Hardware timer that resets the processor unless software services it in time; a windowed watchdog also resets on too-early service (Ch 4, 12).

## D.2 Acronyms

| Acronym | Meaning |
|---|---|
| ABC | A logic synthesis and optimisation system used inside Yosys |
| ADEV | Allan deviation |
| AOCS | Attitude and orbit control system [NASA: GN&C] |
| BCH | Bose–Chaudhuri–Hocquenghem (code) |
| BRAM | Block random-access memory |
| CAN | Controller area network |
| CCSDS | Consultative Committee for Space Data Systems |
| CDR | Critical design review |
| COTS | Commercial off-the-shelf |
| CQFP | Ceramic quad flat package |
| CRC | Cyclic redundancy check |
| CSAC | Chip-scale atomic clock |
| CUC | CCSDS unsegmented time code |
| DMIPS | Dhrystone million instructions per second |
| DRAM, SDRAM | Dynamic RAM, synchronous dynamic RAM |
| ECSS | European Cooperation for Space Standardization |
| EEE | Electrical, electronic and electromechanical (parts) |
| EM | Engineering model |
| EMC | Electromagnetic compatibility |
| EPS | Electrical power system |
| ESCC | European Space Components Coordination |
| FIT | Failures in time: failures per 10⁹ device-hours |
| FPGA | Field-programmable gate array |
| GEVS | General Environmental Verification Standard (GSFC-STD-7000) |
| GPS | Global Positioning System |
| HDL | Hardware description language |
| HIL, SIL | Hardware-in-the-loop, software-in-the-loop |
| HK | Housekeeping (telemetry) |
| I²C | Inter-integrated circuit (bus) |
| JTAG | Joint Test Action Group (test and debug port) |
| LC | Logic cell (iCE40) |
| LDO | Low-dropout linear regulator |
| LEO | Low Earth orbit |
| LFSR | Linear-feedback shift register |
| MBU, MCU | Multiple-bit upset, multiple-cell upset |
| MPE | Maximum predicted environment |
| OBC, OBDH | On-board computer, on-board data handling [NASA: C&DH, command and data handling] |
| PCB | Printed circuit board |
| PDR | Preliminary design review |
| PDU | Power distribution unit |
| PFM | Protoflight model |
| PPS | Pulse per second |
| PROM | Programmable read-only memory |
| PUS | Packet utilisation standard (ECSS-E-ST-70-41C) |
| RHA | Radiation hardness assurance |
| RMAP | Remote memory access protocol (SpaceWire) |
| RS | Reed–Solomon |
| RTL | Register-transfer level |
| SAA | South Atlantic Anomaly |
| SBY | SymbiYosys |
| SEB, SEE, SEFI, SEGR, SEL, SET, SEU | Single-event burnout, effect, functional interrupt, gate rupture, latch-up, transient, upset |
| SEC-DED | Single-error correction, double-error detection |
| SID | Structure identifier (housekeeping) |
| SoC | System on chip |
| SPI | Serial peripheral interface |
| SSO | Sun-synchronous orbit |
| TC, TM | Telecommand, telemetry |
| TCXO | Temperature-compensated crystal oscillator |
| TID | Total ionising dose |
| TMR | Triple modular redundancy |
| TVAC | Thermal vacuum |
| UART | Universal asynchronous receiver-transmitter |
| VCD | Value-change dump (simulation waveform file) |

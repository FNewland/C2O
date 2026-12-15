# Chapter 10 — FPGA technology for space

A field-programmable gate array (FPGA) is a chip full of small, identical logic elements and a programmable network that joins them. Loading a configuration turns that fabric into a specific digital circuit: a detector readout, a compression engine, a SpaceWire router, a whole processor. For a small spacecraft the FPGA fills the space between the processor, which is flexible but slow for work that moves a sample per clock, and a custom chip, which is fast and frugal but costs years and millions to make. This chapter explains what is inside an FPGA, how the three configuration technologies behave in space, how to decide whether a function belongs in software, in an FPGA or in an application-specific integrated circuit (ASIC), and how an FPGA development is organised under ECSS. Chapter 11 then treats the radiation design of FPGA logic, and Chapter 12 takes a design through the open toolchain.

The worked example is the one FPGA EOSAT-1 needs: the payload interface between the ocean-colour imager's focal plane and the 20 GB payload memory. EOSAT-1's configuration does not name an FPGA, so S6 proposes one [EXTENSION E8] and this chapter tests that proposal against the alternatives.

## Learning objectives

By the end of this chapter, you will be able to:

1. Describe the internal architecture of an FPGA (look-up tables, flip-flops, routing, block RAM, DSP, clock management, I/O) and of an FPGA system-on-chip
2. Compare SRAM-based, flash-based and antifuse FPGAs on configuration upsets, power-up, reprogrammability and total ionising dose
3. Decide whether a function belongs in software, an FPGA or an ASIC with a documented trade
4. Lay out the ECSS FPGA development lifecycle and its reviews

---

## 10.1 What is inside an FPGA

### 10.1.1 Logic elements

The basic unit of an FPGA's fabric is a logic element: a look-up table (LUT), a flip-flop and a little dedicated arithmetic logic. A $k$-input LUT is a $2^k$-bit memory addressed by its inputs; whatever bits are stored in it, its output is that Boolean function of the inputs. A four-input LUT (LUT4) holds 16 bits and can implement any of the $2^{16}$ = 65 536 functions of four variables. Larger families use six-input LUTs that can also be split into two smaller ones. The flip-flop after the LUT stores the result on a clock edge, with enable and set or reset inputs that the configuration selects. A dedicated carry chain runs vertically between neighbouring logic elements so that adders and counters do not need general routing for their carries.

A useful lower bound on LUT count follows from the LUT's fan-in. A function of $n$ independent inputs, built as a tree of $k$-input LUTs, needs at least

$$N_{LUT} \geq \left\lceil \frac{n-1}{k-1} \right\rceil$$

LUTs, because each LUT takes in $k$ signals and passes on one, reducing the number of signals still to combine by $k-1$. For even parity of a 32-bit word on LUT4s this gives $\lceil 31/3 \rceil$ = 11. Parity is the building block of the SEC-DED codes of Chapter 5, so the bound is directly useful. Real tools may not reach it. Run without the ABC logic optimiser (`synth_ice40 -noabc`, the setting used for the synthesis numbers of Chapters 10 and 11), the open Yosys flow maps the same 32-bit parity function to 21 LUT4s, because it maps two-input exclusive-OR gates one by one and packs them less tightly; with its default script, which ends in the ABC9 mapper, it uses 12 (Chapter 12, §12.4.1). The difference between 11 and 21 is a reminder that resource estimates come from the tool and the settings actually used, and that the settings belong in the design record.

A 16-bit binary counter with synchronous reset, synthesised by the same flow for the Lattice iCE40, uses 16 LUT4s, 16 flip-flops and 14 carry cells: one LUT per bit to form the sum and apply the reset, one flip-flop per bit, and the carry chain between bits. Chapter 11 starts from this counter to measure what triple modular redundancy costs.

### 10.1.2 Routing, memories, DSP, clocks and I/O

Logic elements sit in a grid of programmable routing: wire segments of various lengths and switch boxes, each switch a transistor controlled by one configuration bit. Routing occupies most of the die area and most of the configuration memory, and space designers feel this in timing and in radiation response. The delay of a path depends on where the placer put its logic and how the router joined it, so timing is known only after place and route. And most configuration bits control routing, so most configuration upsets in an SRAM-based device change connections more often than logic functions (Chapter 11).

Among the logic elements the fabric carries hard blocks that would be wasteful to build from LUTs:

- **Block RAM (BRAM)**: dual-port memories of a few kilobits to tens of kilobits each, used for line buffers, FIFOs and lookup tables. Their contents are user data, and in a radiation environment they upset like any SRAM; some families add built-in error-correcting codes.
- **DSP slices**: hard multiplier-accumulators, used for filters, transforms and the prediction arithmetic of image compressors.
- **Clock management**: phase-locked loops (PLLs) or delay-locked loops that multiply, divide and phase-shift clocks, and dedicated low-skew clock networks that carry them across the die. A clock network is a shared resource with few copies, which matters when Chapter 11 triplicates clocks.
- **I/O banks**: pins that can be set to many electrical standards (single-ended CMOS levels, differential LVDS), with serialisers and deserialisers for fast links and, in larger devices, multi-gigabit transceivers.

Figure 10.1 shows the arrangement schematically.

![Figure 10.1](figures/out/fig_S6_10_1_fabric.png)

**Figure 10.1** — Schematic of an FPGA fabric: logic blocks (LB), block RAM and DSP columns, I/O around the edge and clock management, joined by programmable routing; inset, one logic element with its LUT4, flip-flop and carry chain. Drawn for this book (`figures/scripts/fig_S6_10_1_fabric.py`).

### 10.1.3 FPGA systems-on-chip

An FPGA system-on-chip (SoC) puts a hard processor subsystem (typically one or more ARM cores with caches, a memory controller and peripherals) on the same die as the fabric, with wide buses between them. Software runs on the processor and offloads data-parallel work to the fabric, and the two share external memory. The NASA small-spacecraft avionics survey lists SoC-based OBCs (AMD Zynq class, Microchip PolarFire SoC class) alongside microcontroller and LEON3-FT designs as common choices for small missions [NASA-SOA-AVIONICS]. For radiation design the SoC combines two problem sets: the processor's caches and registers upset like any processor's (Chapters 7 and 8), and the fabric's configuration upsets like any SRAM FPGA's (Chapter 11). Processor and fabric also share power, clock and configuration logic, so a single-event functional interrupt in the shared logic can stop both.

---

## 10.2 Configuration technologies

What happens to the configuration bits under radiation, at power-up and when the design must change in orbit depends on how those bits are stored. Three technologies are in use in space, and the choice among them is usually the first architectural decision of an FPGA design. Figure 10.2 summarises the comparison.

![Figure 10.2](figures/out/fig_S6_10_2_config_tech.png)

**Figure 10.2** — Qualitative comparison of SRAM-based, flash-based and antifuse FPGA configuration technologies for space use. Drawn for this book from the descriptions in ECSS-E-HB-20-40A and the manufacturers' product pages cited in the text (`figures/scripts/fig_S6_10_2_config_tech.py`).

### 10.2.1 SRAM-based: reconfigurable and upset-prone

In an SRAM-based FPGA each configuration bit is a static RAM cell. The device is blank at power-up and must load its configuration, the bitstream, from an external non-volatile memory, which takes milliseconds to hundreds of milliseconds depending on size and interface. During loading, and until the design's own reset logic takes over, the I/O pins are in a defined but inactive state, and the board design must make sure nothing downstream misbehaves in that window.

The SRAM cells are made in the same leading-edge processes as the logic, which gives these devices the highest density and speed of the three technologies and lets them be reprogrammed any number of times, in orbit as well as on the ground. The same cells are as sensitive to single-event upsets as any SRAM. A configuration upset changes the circuit itself: a LUT now computes a different function, or a routing switch connects or disconnects a wire. The change persists until the bit is rewritten. Manufacturers provide configuration-memory scrubbers for this; the AMD Soft Error Mitigation (SEM) controller, for example, is a pre-verified block that detects and corrects soft errors in the configuration memory of AMD FPGAs [AMD-PG036]. Chapter 11 derives how often scrubbing must run.

### 10.2.2 Flash-based: non-volatile configuration

In a flash-based FPGA each routing and logic switch is controlled by a floating-gate (flash) cell that keeps its state without power. The device is live at power-up with its design already in place, needs no external configuration memory, and draws less static power than an SRAM device of similar size. Flash switches do not flip under heavy ions the way SRAM cells do, so the configuration does not need scrubbing in normal operation. The user's flip-flops and block RAM are still ordinary memory elements and still upset, so user-logic mitigation is still required (Chapter 11). Flash cells can be reprogrammed, but the number of programming cycles is limited, and programming in orbit is a deliberate, planned operation.

Microchip's RTG4 family is a radiation-tolerant FPGA built on a fourth-generation flash-based fabric with high-speed serial transceivers [RTG4], and it is the class S6 proposes for EOSAT-1's payload interface [EXTENSION E8]. Total-dose behaviour of floating-gate cells is a known limitation of flash technology: ionising dose slowly discharges the floating gates and shifts the switch thresholds. Each flash part's dose rating must therefore be checked against the mission dose with the margin policy of Chapter 7.

RTG4 enters this book as a class, not as a procurement decision: extension E8 names it so that Chapters 10 and 11 have a real device to work on. The class has export consequences that a team must record before it buys a part; the notice at the front of this book applies to the rest of this paragraph and to the next. RTG4 is of US origin (Microchip Technology). Its published total-dose rating is above 100 krad(Si), with single-event latch-up immunity above an LET of 103 MeV·cm²/mg [RTG4]. Canada's Export Control List item 5504.2.g needs all of five thresholds, the first being a total dose of 5 × 10⁵ rad(Si), so on that reading the part does not meet 5504.2.g and is not a controlled good on that ground under the *Defence Production Act* schedule `[ASSUMPTION: the paragraph number and the five threshold figures are to be confirmed against the Export Control List, SOR/89-202, Group 5, item 5504, in the version in force]`. As a US-origin part it keeps its US classification. Before procurement the team records the maker's published export classification (its ECCN, or a USML category if Microchip gives one) in the bill-of-materials classification record that L1, *Space Law, Licensing and Export Control*, Chapter 8 describes. A USML part would be a controlled good in Canada under section 2 of the schedule, and its re-export would need US approval.

A part made in the European Union has an export side of its own. EOSAT-1's processor, the GR712RC, is a Swedish radiation-tolerant device with a total-dose rating of 300 krad(Si) (Chapter 3, §3.3.2), and its sale to a Canadian buyer falls under the Union's dual-use regulation, Regulation (EU) 2021/821. The seller holds the export authorisation and asks the buyer for an end-use statement; Canada is among the destinations of a Union general export authorisation, and whether that authorisation covers a given part depends on exclusions that were not read for this edition `[ASSUMPTION: to be confirmed with the seller and against Annexes I and II of Regulation (EU) 2021/821]`. The team records the seller's classification of the processor in the same bill-of-materials record as the FPGA's, and checks the processor against item 5504.2.g with the same five thresholds.

### 10.2.3 Antifuse: one-time programmable

An antifuse is a link that is open when manufactured and is made to conduct permanently by a programming pulse. An antifuse FPGA is programmed once, on the ground, and is then a fixed circuit. It is live at power-up, has no configuration memory to upset, and has a long history in flight control and glue logic. Its drawbacks follow from the same property: no in-orbit changes, a design error found after programming costs a new part (and often a board rework), and densities are the lowest of the three technologies. Programmes that use antifuse parts verify their designs more thoroughly before programming for this reason.

### 10.2.4 Power-up, configuration loading and I/O behaviour

The configuration technology also decides what the rest of the board sees in the first second after power is applied, which is a frequent source of integration problems. An SRAM device passes through a sequence: its internal power-on reset releases, it clears its configuration memory, it reads the bitstream from an external flash over a serial or parallel interface, it checks the bitstream's CRC, and only then does it release its I/O and start the user design. Until that point the pins sit in a state the manufacturer defines (often weakly pulled up), and any line that commands something, a power switch, a heater or a motor driver, needs an external pull resistor that holds it in its safe state. If the CRC check fails, the device stays unconfigured; the board needs a way to retry, to fall back to a second bitstream image, or to report the failure, in the same way as the boot chain of Chapter 4 falls back to a second software image.

A flash or antifuse device starts its user design within a short power-on delay, with no external memory to read and no CRC failure path. Its I/O can still glitch while supplies ramp, so the same rule about safe-state pull resistors applies, but the window is shorter and the failure path simpler. For EOSAT-1's payload interface the difference matters at each imaging pass: the payload line is switchable and off by default (`eps.yaml`), so the FPGA is powered up for each acquisition, and an SRAM device would load its bitstream every time.

The configuration memory of an SRAM device is itself a part to qualify. It is a non-volatile memory exposed to the same dose and single-event effects as the OBC's flash (Chapter 5), it must hold the image for the mission life, and if it is corrupted the FPGA will not start. Designs that cannot afford that single point keep two images in separate devices, with a selection scheme that a ground command or a watchdog can switch.

### 10.2.5 Choosing among them

The comparison comes down to a short set of questions. Does the design have to change after launch? Only SRAM devices make that routine. Can the system tolerate, or detect and repair, a circuit that changes itself? If not, flash or antifuse removes the configuration-upset problem at its source. How much logic and speed does the function need? The densest and fastest devices are SRAM-based. ECSS-E-HB-20-40A treats the mitigation techniques for each technology in detail [ECSS-E-HB-20-40A].

---

## 10.3 Radiation-tolerant FPGA families and FPGA SoCs

Space FPGAs come in grades that differ in how much of the radiation problem the manufacturer has already solved.

**Radiation-hardened or radiation-tolerant parts** are designed and qualified for space. They have guaranteed total-dose and single-event latch-up figures, published single-event test data, and often built-in mitigation (hardened flip-flops, error-correcting block RAM, triplicated configuration control logic). The flash-based RTG4 is an example [RTG4], as is the space-grade line of AMD's SRAM devices that the SEM controller supports [AMD-PG036]. They cost tens to hundreds of times more than commercial parts and lag them by a process generation or more.

**Commercial parts with space heritage** are ordinary industrial or automotive devices that have been radiation-tested by users and flown, often many times, on small spacecraft. The NASA avionics survey describes the widespread use of such parts in CubeSat OBCs, with the mitigation done at board and system level: watchdogs, power cycling, error-correcting memory and scrubbing [NASA-SOA-AVIONICS]. The risk is in lot-to-lot variation and in latch-up, which Chapter 7's radiation hardness assurance flow addresses through lot testing under ECSS-Q-ST-60-15C [ECSS-Q-ST-60-15C-R1].

**Commercial parts without heritage** need the full test campaign before they can be relied on, and are usually confined to non-critical functions or to missions that can accept their loss.

For a 6U spacecraft with a three-year design life [EOSAT1_SERIES_BASELINE] in a 513 km sun-synchronous orbit, the dose behind the 2.5 mm aluminium-equivalent shielding the series fixes for avionics is modest (Chapter 7 computes it), so total dose rarely decides the FPGA choice. Single-event effects and the design effort to mitigate them usually do.

---

## 10.4 Software, FPGA or ASIC?

Any digital function can in principle be done in software on a processor, in an FPGA or in an ASIC. The choice is a trade with a small number of criteria that recur in almost every case.

**Throughput and determinism.** A processor executes instructions one after another (or a few at a time). An FPGA executes the whole datapath every clock, in parallel, with cycle-exact timing. When a function must handle a sample every few nanoseconds, or respond within a fixed number of clock cycles, the processor cannot keep up no matter how the software is written.

**Power.** For a fixed data-parallel task an FPGA uses less energy per operation than a general processor, and an ASIC less again, because neither fetches or decodes instructions.

**Development effort and change.** Software is the easiest to write, test and change, in orbit included. FPGA design takes longer and needs a separate verification discipline (Chapter 12). An ASIC takes longest, costs the most to develop, and cannot be changed after fabrication.

**Radiation.** Software inherits the processor's protection (EDAC, watchdog, the hardware of Chapter 8). An FPGA needs its own mitigation, which depends on its technology. An ASIC can be designed with hardened cells, at a cost.

**Volume and cost.** An ASIC pays off only when many units are built or when its power, mass or performance advantage is decisive; neither applies to a single CubeSat.

Table 10.1 applies these criteria to the digital functions near EOSAT-1's data path. It shows the usual small-spacecraft pattern: control, sequencing and anything that changes during the mission stay in software; the functions that touch every sample go to hardware.

**Table 10.1** — Allocation of digital functions on EOSAT-1 to software or FPGA, with the deciding criterion.

| Function | Allocation | Deciding criterion |
|---|---|---|
| Telecommand decoding, PUS services, mode management | OBC software | Changes during the mission; low rate |
| Housekeeping acquisition over CAN | OBC software with CAN controller hardware | Low rate (Chapter 6); controller handles bit timing |
| Watchdog, EDAC, memory scrubbing | OBC hardware (processor and memory controller) | Must work when software has failed (Chapters 4, 8) |
| On-board time counter and PPS capture | OBC hardware timer | Latency and determinism (Chapter 9) |
| Detector readout and line formatting | Payload FPGA | 96 Mbit/s, cycle-exact timing |
| CCSDS-123 compression front end | Payload FPGA | Operations per pixel at 8 Mpixel/s |
| Writing to the 20 GB payload memory | Payload FPGA memory controller | 12 MB/s sustained, error-correcting code on write |
| Image scheduling, file management, downlink selection | Payload controller or OBC software | Operator-driven, low rate |

*[Source: EOSAT-1 configuration (`obdh.yaml`, `payload.yaml`, manual 04) and this chapter's analysis.]*

A practical screen is to ask first whether software on the available processor can meet the throughput requirement at all, with the required margin. If it cannot, the choice is between FPGA and ASIC, and for one-off small spacecraft that is almost always an FPGA. Worked example 10.1 applies the screen and then the trade to EOSAT-1.

---

## 10.5 The FPGA development lifecycle (ECSS-E-ST-20-40C, ECSS-Q-ST-60-03C)

ECSS treats FPGA and ASIC development as an engineering discipline with its own requirements. ECSS-E-ST-20-40C, *ASIC, FPGA and IP Core engineering* (October 2023), defines engineering requirements for developing digital devices such as ASICs and FPGAs, and IP cores, and applies to each monolithic die; it does not cover the selection, procurement or use of the devices themselves, which belong to the component standards [ECSS-E-ST-20-40C]. Its companion ECSS-Q-ST-60-03C sets the product assurance requirements on the same developments, including the reuse of IP cores [ECSS-Q-ST-60-03C]. Together they replace ECSS-Q-ST-60-02C of 2008, which older programmes still cite [ECSS-Q-ST-60-02C]. ESA's microelectronics development methodology places the same flow in the agency's wider practice for ASIC and FPGA work [ESA-MDM].

Like other ECSS standards, E-ST-20-40C is tailored to the project. A small mission holds fewer reviews than the standard has activities, yet it needs evidence for each of them: a specification that can be verified, an architecture that has been reviewed, a design verified against the specification before it is committed to hardware, and validation of the programmed device on a representative board. Figure 10.3 shows a flow that a small project commonly uses, with the project reviews at which each body of evidence is presented. The standard's own clauses set out the required activities and documents; the review names in the figure are the system-level reviews a CubeSat programme typically holds, and a project maps the standard's milestones onto them in its tailoring.

![Figure 10.3](figures/out/fig_S6_10_3_lifecycle.png)

**Figure 10.3** — An FPGA development flow for a small mission and the project reviews that gate it. The activities follow the scope of ECSS-E-ST-20-40C; the mapping of reviews is a common small-mission tailoring of it (`figures/scripts/fig_S6_10_3_lifecycle.py`).

The activities in the flow are as follows.

**Requirements and FPGA specification.** The device requirements flow down from the unit (here the payload interface board) and are written so that each can be verified: interfaces with timing, throughput, latency, power, the radiation environment and the mitigation required, resource and timing margins at the end of design. The specification is reviewed at the system requirements review (SRR) or its unit-level equivalent.

**Architecture and partitioning.** The design is divided into blocks with defined interfaces; the clocking and reset scheme is fixed; the mitigation strategy is chosen (Chapter 11); the target device is selected with its resource estimate. The device and the architecture are reviewed at the preliminary design review (PDR).

**Detailed design and verification.** The blocks are written in a hardware description language (HDL) and verified in simulation against the specification, with coverage measured, and where practical with formal property checks. Verification of an FPGA design is the largest single activity and is planned from the specification at the start of the project. The verified design is reviewed at the critical design review (CDR).

**Synthesis, place and route, timing closure.** The tools turn the HDL into a netlist, place it on the device and route it; static timing analysis confirms that every path meets its constraint at the worst-case process, voltage and temperature corners. Mitigation that synthesis might remove (the triplicated logic of Chapter 11, which a tool sees as redundant) is checked in the netlist.

**Validation on hardware.** The programmed device is tested on an engineering-model board in its real interfaces, including fault injection where the mitigation is to be demonstrated (Chapter 11). Results feed the qualification or acceptance review (QR or AR).

**Release, flight programming and handover.** The configuration is placed under configuration control with its source, tool versions and settings; the flight part is programmed and verified by readback; the documentation is handed to the teams who will integrate and operate it.

Small teams gain most from a pair of practices in the standards. The first is independence: the person who verifies a block should not be the person who wrote it, because the same misunderstanding of the specification otherwise appears in both design and test. The second is that tool versions and settings are part of the configuration. The parity example of Section 10.1.1 shows the same source giving 11 or 21 LUTs depending on whether one optimisation pass ran, and a different tool version can change timing, resource use and the survival of mitigation logic.

---

## 10.6 EOSAT-1's payload interface

The ocean-colour imager is a pushbroom: a linear detector array of 8 192 pixels in each of 4 spectral bands, read out at 12 bits per pixel, one line every $1/244$ s while the spacecraft moves along track (`payload.yaml`). The raw stream goes to a 20 GB payload memory, behind which the CCSDS-123 compressor reduces the data before storage. The configuration records that the 244 Hz line rate was sized at an earlier 450 km altitude and that at 513 km the velocity-matched rate would be about 211 Hz; S6 sizes the interface for the configured 244 Hz, which is the higher and therefore conservative rate.

**Worked example 10.1. The payload-interface FPGA.** *Inputs.* From `payload.yaml`: 8 192 pixels across track, 4 bands, 12 bits per pixel, 244 Hz line rate, 2 048 lines in a commanded strip, 4 MB configured image size, 20 000 MB payload store. From `eps.yaml`: payload imaging power 5.5 W. From S6 extensions: OBC processor 1.25 DMIPS/MHz × 80 MHz = 100 DMIPS on one core [EXTENSION E1], CPU baseline load 35 % (`obdh.yaml`), dual CAN at 1 Mbit/s and RS-422 at 2 Mbit/s [EXTENSION E6], FPGA power budget 1.5 W [EXTENSION E8].

*Step 1: the data rate.* Pixel rate = 8 192 × 4 × 244 = 7.995 Mpixel/s; bit rate = 7.995 × 12 = 95.94 Mbit/s, or 11.99 MB/s. The configuration quotes 96 Mbit/s, which agrees. A configured 4 MB frame is read out in 0.334 s. The physical frame implied by the focal-plane geometry is 8 192 × 4 × 12 bit × 2 048 lines = 100.7 MB, read out in 8.39 s, which equals 2 048 lines / 244 Hz as it must. The payload configuration records the factor of 25 between the two frame sizes as a deliberate courseware simplification; the interface hardware must handle the physical rate whichever frame size the planner books.

*Step 2: the software screen.* Can the OBC handle the pixels in software? With 65 DMIPS free after the 35 % baseline load, the processor has 65 × 10⁶ / 7.995 × 10⁶ = 8.1 instructions per pixel, or 12.5 per pixel if the whole core were given over. Reading a sample from an interface, storing it and advancing a loop already takes several instructions, before any compression, error checking or memory management. The processor also has no interface that can receive 96 Mbit/s: the stream is 96 times the CAN bit rate and 48 times the RS-422 link. Software on the OBC fails the throughput screen by a wide margin, and an ASIC is excluded for a single spacecraft on cost and schedule. The trade is therefore between FPGA technologies.

*Step 3: the configuration-upset exposure of an SRAM device.* For a mid-range SRAM FPGA with $10^8$ configuration bits (an assumption to be replaced by the selected part's bitstream size), and a per-bit upset rate between $1.25 \times 10^{-10}$ and $1.25 \times 10^{-9}$ per bit per day (the range of D1's one to ten upsets per day per gigabyte rule, S6 NUMBERS H3b), the configuration memory takes 0.0125 to 0.125 upsets per day, or 14 to 137 over the three-year design life. At the simulator's training rate of $4.95 \times 10^{-9}$ per bit per day the figure is 0.495 per day. A flash device takes none in its configuration. Chapter 11 turns these numbers into scrub periods and failure probabilities.

*Step 4: the trade.* Two candidates remain: (A) a flash-based radiation-tolerant FPGA of the RTG4 class; (B) an SRAM-based FPGA with configuration scrubbing by a SEM-type controller. Criteria were derived from the payload interface requirements and weighted before scoring, following the trade-study practice of the systems-engineering method: configuration-upset handling 0.30, throughput headroom 0.15, power 0.15, development effort and tools 0.15, in-orbit reprogramming 0.10, heritage, supply and cost 0.15. Table 10.2 gives the scores (1 poor to 5 best) and their basis.

**Table 10.2** — Weighted trade for EOSAT-1's payload-interface FPGA (`analysis/ch10_fpga_trade.py`).

| Criterion | Weight | A: flash (RTG4 class) | B: SRAM + scrubbing | Basis for the scores |
|---|---|---|---|---|
| Configuration-upset handling | 0.30 | 5 | 2 | A has no configuration upsets; B needs a scrubber, TMR of critical logic and the analysis of Chapter 11 |
| Throughput headroom | 0.15 | 4 | 5 | Both handle 96 Mbit/s and a compression front end; B families offer more logic and DSP |
| Power | 0.15 | 4 | 3 | Flash has lower static power and no configuration memory to power; both fit 1.5 W of the 5.5 W imaging budget |
| Development effort and tools | 0.15 | 3 | 4 | B's vendor tools and scrubber IP are widely used; A's flow is narrower |
| In-orbit reprogramming | 0.10 | 3 | 5 | A can be reprogrammed with limited cycles as a planned operation; B routinely |
| Heritage, supply and cost | 0.15 | 3 | 3 | Both are space-grade parts with comparable cost and lead time |
| **Weighted total** | 1.00 | **3.90** | **3.35** | |

*[Source: scores are the author's engineering judgement for this edition, stated so that a reader can change them and rerun the script.]*

*Step 5: sensitivity.* Raising or lowering any single weight by 20 % (and renormalising the others) never changes the winner. The winner changes only if the weight on configuration-upset handling falls below 0.143, with the other weights scaled in proportion. Drawing 20 000 weight vectors from a Dirichlet distribution centred on the chosen weights, A wins in 98.7 % of draws. Drawing them with no preference at all (uniform over all weightings), A wins in 46.6 %. That last figure is the important one for the review: the decision rests on the programme's view that upset handling is the most important criterion, and a reviewer who disagrees with that weighting will reach a different answer.

*Result.* Option A, a flash FPGA of the RTG4 class, is preferred, with a weighted score of 3.90 against 3.35, and the ranking survives a ±20 % change in any single weight. Its assumed 1.5 W is 27 % of the 5.5 W imaging budget.

*Sanity checks.* The bit rate matches the configured 96 Mbit/s. The readout time of the physical frame equals the strip time computed independently from lines and line rate. The software screen is insensitive to the exact DMIPS figure: even a processor three times faster would offer only 24 instructions per pixel after the same baseline load with no interface able to accept the stream.

> **S6-DR-18. The EOSAT-1 configuration has no element able to receive the focal-plane stream.** The configuration specifies a 96 Mbit/s readout but names no hardware between the detector and the payload memory, and the OBC's buses carry at most 2 Mbit/s. Worked example 10.1 shows that a dedicated FPGA is required. Options: (a) adopt extension E8 (flash FPGA on the payload interface board) into the baseline, with its power counted inside the 5.5 W imaging figure; (b) treat the focal plane, interface and memory as one vendor-supplied payload unit whose internal design is outside the spacecraft baseline, and record the 96 Mbit/s interface as an internal payload requirement; (c) adopt an SRAM FPGA, accepting the scrubbing and analysis of Chapter 11. S6 recommends (a) and notes that P1, *Optical Payloads*, owns the detector side of the interface. The finding is entered in Appendix E.

---

## 10.7 What the FPGA hands to software and operations

An FPGA on the payload board is a hardware unit with its own configuration, its own failure modes and its own telemetry. The handover to S7 and O1 carries the following items. First, the register map the OBC or payload controller uses to command and monitor the FPGA, with the reset value and the meaning of every bit, which the flight software treats as a hardware interface. Second, the configuration identity: a version register, readable in telemetry, that says which bitstream (for an SRAM device) or which programmed design (for flash) is running, so that operators can confirm what is flying after any reprogramming. Third, the health indicators of the mitigation: corrected-error counts, scrub status and the reason for the last reset, which Chapter 11 specifies.

---

## Summary

An FPGA is a grid of LUT-based logic elements, flip-flops, block RAM, DSP slices, clock networks and configurable I/O, joined by programmable routing that holds most of the configuration bits. A function of $n$ inputs needs at least $\lceil (n-1)/(k-1) \rceil$ $k$-input LUTs; the open flow without its logic optimiser used 21 LUT4s for a 32-bit parity that can be done in 11, and a 16-bit counter used 16 LUT4s, 16 flip-flops and 14 carry cells. SRAM-based devices are densest and freely reprogrammable but their configuration upsets; flash devices hold their configuration without scrubbing and are live at power-up; antifuse devices are fixed after one programming. ECSS-E-ST-20-40C and ECSS-Q-ST-60-03C govern the development, which a small mission tailors onto its SRR, PDR, CDR and QR or AR. For EOSAT-1 the 96 Mbit/s focal-plane stream leaves the OBC with 8.1 instructions per pixel and no interface fast enough, so an FPGA is needed (finding S6-DR-18); a flash FPGA of the RTG4 class scores 3.90 against 3.35 for an SRAM part with scrubbing, a result that holds for any ±20 % change in a single weight but rests on weighting upset handling highly.

---

## Problems

**10.1** Using the LUT-tree bound, how many LUT4s does a 64-bit even-parity function need at minimum? How many LUT6s?
*Answer:* $\lceil 63/3 \rceil$ = 21 LUT4s; $\lceil 63/5 \rceil$ = 13 LUT6s.

**10.2** An SRAM FPGA has $10^8$ configuration bits. At the top of D1's rule of thumb ($1.25 \times 10^{-9}$ upsets per bit per day), how many configuration upsets should EOSAT-1 expect per day and over its three-year design life? Repeat at the simulator's training rate.
*Answer:* 0.125 per day and 137 over three years; 0.495 per day and 542 over three years.

**10.3** In Table 10.2, find the weight on configuration-upset handling (other weights scaled in proportion) at which the two options score equally. Then explain why the uniform-weight Monte Carlo result (A wins 46.6 % of draws) matters to the reviewer.
*Answer:* 0.143. Without a stated preference the two options are roughly level; the choice of A depends on the programme ranking upset handling first, and the review should test that ranking explicitly.

**10.4** EOSAT-1's payload FPGA is a small design (a readout interface, a compression front end and a memory controller). Which reviews of Figure 10.3 would you hold as separate meetings, and which would you combine with the payload board's own reviews? Justify in two or three sentences.
*Answer (indicative):* Hold the FPGA specification review with the payload SRR and the architecture review with the board PDR; hold a separate FPGA CDR because the verification evidence is specific to the HDL; combine hardware validation with the board's acceptance review.

**10.5** List four risks of reprogramming a flash FPGA in orbit and one control for each.
*Answer (indicative):* Power interruption during programming (program only in sunlight with battery margin and a verified fallback design); programming-cycle wear (count cycles against the data-sheet limit); a faulty new design (validate on the engineering model with flight-like inputs first); loss of command link to the payload during programming (the OBC keeps the payload power switch and can revert by power cycle).

**10.6** A team proposes to run EOSAT-1's CCSDS-123 compressor in software on the payload controller, a processor rated at 400 DMIPS, while the FPGA only buffers lines. Using the pixel rate of Worked example 10.1, how many instructions per pixel are available if the processor does nothing else? What would you ask the team to show?
*Answer:* 400 × 10⁶ / 7.995 × 10⁶ = 50 instructions per pixel. Ask for a measured cycles-per-pixel figure for the compressor on that processor, with margin, or a plan to compress from the buffer at a lower rate between strips (the strip lasts 8.39 s, and the duty cycle allows it).

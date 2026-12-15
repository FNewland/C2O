# Chapter 1 — The on-board computer in the spacecraft

> **Recommended background.** Volume D1, *Concurrent Spacecraft Design*, Chapter 12 §12.3 (sizing an on-board computer and its storage); volume O1, *Spacecraft Mission Operations*, Chapter 2 (the EOSAT-1 flight example) and Chapter 3 (packets and services). Basic digital electronics: binary arithmetic, registers, clocks and serial links.

Every spacecraft subsystem talks to the on-board computer, and almost every operator decision ends up as a telecommand that the computer decodes, checks, schedules and executes. When the computer stops, the spacecraft keeps flying its orbit, but it loses its pointing, its recording and its link with the ground, and within hours it may lose control of its own battery and heaters. The on-board computer (OBC) is therefore designed as carefully as any structure or power system, against requirements that start with the mission and end with a verification method for each line.

This chapter places the OBC inside the spacecraft. It lists what the computer does and on what timescales, separates the parts of each function that belong to hardware, to boot firmware and to flight software, and shows how mission needs turn into a short set of verifiable hardware requirements. It then describes EOSAT-1's data handling subsystem as the configuration and the manuals define it, works the requirement flow for that subsystem as the chapter's main example, and maps the standards that govern the work. The last section explains how the rest of the book uses the simulator and the analysis scripts.

## Learning outcomes

After this chapter you will be able to:

1. List the functions an OBC performs (command decoding, telemetry formatting, storage, time, control loops, fault detection) and allocate each to hardware, firmware or flight software with a reason.
2. Trace an OBC requirement from a mission requirement through the lifecycle to a verification method, and write the result as a verification-matrix entry.
3. Read EOSAT-1's data handling description and identify its single points of failure.
4. Name the standards families (ECSS E-50, E-20-40, Q-60, Q-70 and the CCSDS recommendations) that govern OBC hardware, and give the NASA document that plays the same role where one exists.

---

## 1.1 What the OBC does

### 1.1.1 Functions and their timescales

An OBC is a small, conservative computer with an unusual job description. It must run for years without a reset button, survive radiation that would corrupt an office computer's memory every few days, and keep doing its core tasks when parts of the spacecraft around it have failed. The functions it carries fall into six groups, each with its own timescale.

**Telecommand reception and execution.** Telecommands arrive from the transceiver as transfer frames. The OBC (or a decoder beside it) checks each frame, extracts the space packets inside, checks their cyclic redundancy code, authenticates the critical ones, and either executes them at once or files them for later execution at a time tag. EOSAT-1 counts received, executed and rejected telecommands in parameters 0x0304 to 0x0306, and rejects any telecommand that fails its CRC-16 or authentication check (`manual/04_obdh.md` §4). The work for one telecommand takes milliseconds; the scheduled ones may wait days.

**Telemetry generation.** The OBC samples parameters from every subsystem, packs them into housekeeping structures and wraps each structure in a space packet [CCSDS-133.0-B-2] with a PUS secondary header [ECSS-E-ST-70-41C]. EOSAT-1 defines eleven housekeeping structures with intervals from 1 s to 60 s (§1.3.2). Events, command verification reports and memory dumps travel the same way.

**Storage.** Telemetry generated out of contact goes into packet stores for later downlink (PUS service 15), and software images and configuration tables sit in non-volatile memory. Storage operations run on timescales of seconds to hours.

**Time.** The OBC keeps on-board time, stamps every packet with it, synchronises it to the ground or to GPS, and distributes it to units that need it. The oscillator ticks in nanoseconds; the drift that matters builds up over hours (Chapter 9).

**Control loops and autonomy.** In a centralised architecture such as EOSAT-1's, the attitude estimation and control algorithms, the thermal heater logic and the battery management rules run on the OBC. Control loops run at 0.25 s to 1 s periods; mode management and autonomy rules act over seconds to days.

**Fault detection, isolation and recovery (FDIR).** The OBC watches its own health and that of the spacecraft. At the bottom of the hierarchy, hardware detects and corrects single memory errors in nanoseconds and resets a hung processor within seconds; above that, software monitors parameters against limits and takes actions such as a switch to safe mode. EOSAT-1's on-board rules include a safe-mode transition when the OBC board exceeds 65 °C and a spacecraft emergency after more than four reboots (`subsystems/fdir.yaml`).

This list differs from that of a ground computer in the spread of its timescales: a single board handles events from the nanosecond (a bit flip corrected on read) to the multi-year (a cumulative radiation dose), and in that several functions must keep working when the processor itself is not running correctly. Reset, error correction and the watchdog are designed to act on a processor that is executing garbage, which forces them into hardware. Table 1.1 lists the functions with their timescales and the layer that usually carries each.

**Table 1.1** — OBC functions, timescales and their usual allocation (see Figure 1.1 for EOSAT-1).

| Function group | Typical timescale | Usual home | Why there |
|---|---|---|---|
| Reset, watchdog, power-on sequencing | ms to s | Hardware | Must act when the processor is hung |
| Error detection and correction in memory | ns per access | Hardware (memory controller) | Must be transparent and as fast as the memory |
| Telecommand frame checks | ms | Hardware decoder or boot firmware | Must work when the application is not running |
| Boot image selection and integrity check | s | Boot firmware in write-protected memory | Must work after any software corruption |
| Telemetry formatting, storage, services | s to h | Flight software | Changes with operations; must be patchable |
| Control loops, autonomy, software FDIR | 0.25 s to days | Flight software | Algorithms evolve during the mission |

![Figure 1.1](figures/out/fig_S6_01_1_function_map.png)

**Figure 1.1** — Allocation of twelve OBC functions to hardware, boot firmware and flight software, with their timescales. A filled circle marks the implementation that carries the function; an open circle marks a supporting role.

### 1.1.2 Hardware, firmware and software: where S6 stops and S7 starts

The allocation in Figure 1.1 follows from a simple test: what has to keep working when the layer above it has failed? A watchdog that depended on the application software to reset the processor would never fire in the case it exists for. A boot loader stored in the same flash device as the application it loads could be overwritten by the same faulty upload. Each layer therefore rests on a smaller, simpler and better-protected layer below it.

**Hardware** here means logic that runs without fetching instructions: the processor's memory controller with its error-correcting code, the timers, the watchdog counter, the reset supervisor, the bus controllers and any functions placed in a field-programmable gate array (FPGA). Hardware functions are fixed at manufacture (or at FPGA programming) and verified once by test and analysis.

**Firmware** means the small programs held in write-protected memory: the primary and backup boot loaders, the self-test, and the code that can receive a new software image even when the application is broken. EOSAT-1's boot loader accepts a restricted command set, emits only the beacon packet and waits for a ground command to boot the application after first power-on (`manual/04_obdh.md` §3.2).

**Flight software** means the application image: the real-time operating system (RTEMS on EOSAT-1), the PUS services, the attitude and thermal algorithms and the software part of FDIR. It is uploaded, patched and replaced in orbit.

This book covers the hardware and the hardware facts the firmware and software depend on. Volume S7, *Flight Software*, covers the operating system, scheduling, the flight-software architecture, the PUS service implementations and software FDIR. The interface between the two is a list of facts S6 must state and S7 must respect: the memory map and which regions are writeable, the interrupt and timer resources, the watchdog contract (timeout, how it is kicked, what it resets), the behaviour of error correction and scrubbing, the time hardware, and what the boot loader checks before it hands over. Chapters 4, 5 and 9 write those facts down for EOSAT-1.

A boundary that looks clean on paper leaks in practice. The CPU budget of Chapter 3 depends on how S7 structures its tasks; the watchdog timeout of Chapter 4 depends on the longest legitimate gap between software kicks; the scrub period of Chapter 8 depends on how much memory bandwidth the software leaves free. Each of these is settled by negotiation between the hardware and software teams, and the agreed values go into an interface control document so that neither side can change them alone.

---

## 1.2 From mission need to OBC requirements

### 1.2.1 Requirement sources

Nobody starts an OBC design from a blank sheet. The computer inherits its requirements from five places, and a design team that writes requirements without tracing them to one of these will either over-specify the hardware or miss a case.

**Payload data.** The payload decides how much data the spacecraft generates, how fast, and where it is stored. On EOSAT-1 the image pixels go straight from the imager to the payload's own 20 GB mass memory and are downlinked by the large-data transfer service (S13); the OBC stores only the 20-octet product records that describe each image (`mcs/pus_services.yaml`, comment on the science store). That decision, made at system level, keeps the OBC's buses and storage at housekeeping size and lets a dual CAN bus suffice (Chapter 2).

**Control loops.** The attitude control system decides the loop rate and the computation per cycle, which set the processor throughput and the interrupt latency. A design that runs the control law on the OBC (centralised) needs more throughput and tighter scheduling than one in which the attitude unit has its own processor.

**Autonomy and operations.** The operations concept decides how long the spacecraft must run without contact, how many time-tagged commands it must hold, how much telemetry it must store between passes, and how quickly the OBC must recover from a fault. Volume O1 records that EOSAT-1's longest gap between contacts, over all its ground stations, is 79.3 minutes (O1 `NUMBER_LOG.md`).

**Lifetime.** The design life (three years for EOSAT-1, `subsystems/eps.yaml design_life_years`) and the active phase (two years, `orbit.yaml`) set the reliability target, the cumulative radiation dose and the write endurance needed from flash memory.

**Environment.** The orbit sets the radiation environment and the thermal design sets the board temperature range. EOSAT-1 flies at 513 km in a sun-synchronous orbit at 97.39° inclination (`orbit.yaml`), which takes it through the South Atlantic Anomaly several times a day and over both polar caps every orbit (Chapter 7).

Each source yields requirements in the "shall" form, with a number and a unit. The test of a good OBC requirement is the one used for any requirement: can somebody, at the end of the project, show that it is met? "The OBC shall be reliable" fails the test. "The probability that at least one OBC is able to perform the data handling function at the end of the three-year design life shall be at least 0.99" passes it, provided the analysis method is agreed.

### 1.2.2 Verification methods for computer requirements

ECSS-E-ST-10-02C defines four verification methods: test, analysis, review of design and inspection [ECSS-E-ST-10-02C-R1]. Review of design means verification by approved records that show the requirement is met, such as design documents, reports and drawings; inspection means verification by visual determination of physical features, including conformance to drawings and workmanship standards, and conformance of source code to coding standards. The same standard defines verification stages (qualification, acceptance, pre-launch and in-orbit) and levels from equipment up to the overall system. NASA practice lists demonstration as a separate method; volume D2, *Space Systems Engineering*, sets out the correspondence.

*[Source: ECSS-E-ST-10-02C Rev.1, clauses 5.2.2 and 5.2.4.]*

Computer requirements map onto these methods in recognisable patterns.

- **Throughput and timing** are verified by analysis early (a CPU budget from benchmark figures, Chapter 3) and by test late (load and worst-case execution time measured on the engineering model with flight software, Chapter 14). Analysis alone is not enough, because cache and bus effects make the measured worst case larger than the estimate.
- **Storage capacity** is verified by review of design (the memory map shows the sizes) and by test (fill the store in a hardware-in-the-loop run and confirm it wraps or stops as specified).
- **Reliability** is verified by analysis only: no test can demonstrate a failure probability of a few parts in a thousand over three years on one unit. The analysis rests on part failure rates and on the redundancy model (Chapter 2, Chapter 13).
- **Radiation tolerance** is verified by review of design against part test data, supplemented by analysis of the mission dose and upset rate (Chapters 7 and 8). Test is used for parts that have no data.
- **Environmental survival** (temperature, vibration, thermal vacuum, electromagnetic compatibility) is verified by test at unit level (Chapter 14).
- **Workmanship and configuration** (the debug port closed, the right image loaded, the right components fitted) are verified by inspection.

A verification matrix lists each requirement with its method, the level and stage at which it is closed, and the evidence document. It is built at the same time as the requirement, because a requirement that nobody can verify must be rewritten before anyone designs to it.

---

## 1.3 EOSAT-1's data handling subsystem

### 1.3.1 OBC-A and OBC-B, the watchdog and the dual CAN bus

EOSAT-1 is a 6U Earth-observation CubeSat of 12.378 kg wet mass, flying an ocean-colour imager from a 513 km sun-synchronous orbit; volume O1 Chapter 2 describes the whole spacecraft. Its data handling subsystem is defined by manual 04 (`manual/04_obdh.md`, document EOSAT1-UM-OBDH-005 Issue 2.0), by the configuration file `subsystems/obdh.yaml` and by the simulator model `obdh_basic.py` that implements them. Figure 1.2 shows the OBC and its neighbours.

![Figure 1.2](figures/out/fig_S6_01_2_obc_context.png)

**Figure 1.2** — EOSAT-1's on-board computer in context: the cold-redundant OBC pair, its unswitchable power line, the dual CAN bus to the subsystems, the TT&C link to the ground, the time reference and the payload's separate data path. Drawn from manual 04 §2 and §3.6, `subsystems/eps.yaml` and `telemetry/hk_structures.yaml`.

The subsystem has four parts.

**Two identical OBCs in cold redundancy.** OBC-A is the primary and OBC-B is normally unpowered. Each carries a LEON3-FT processor (a fault-tolerant SPARC V8 design) at 80 MHz, 256 MB of RAM protected by error detection and correction (EDAC), 2 GB of flash mass memory, and runs the RTEMS real-time operating system (`manual/04_obdh.md` §2.1). The manual does not name a device; this book takes the Frontgrade Gaisler GR712RC, a dual-core LEON3FT system-on-chip, as the processor [EXTENSION E1], a choice the series baseline adopts for all volumes (`books/kit/EOSAT1_SERIES_BASELINE.md`). Its data sheet quotes 1.5 W at 80 MHz, a total ionising dose tolerance of 300 krad(Si), and interfaces that include two CAN 2.0B controllers [GR712RC].

**One power line for both units.** Both OBCs are fed from the unswitchable `obc` line of the power distribution module (line 0), so the computer is always on after separation (`manual/04_obdh.md` §2.1; `subsystems/eps.yaml` lists `obc: true` as non-switchable). Unit selection is internal to the OBC. The power budget allocates 6.0 W to this line, of which 3 W is the OBC board and 3 W is power-distribution housekeeping (`subsystems/eps.yaml obc_power_w`), and the thermal model dissipates 3.0 W in the OBC node (`subsystems/tcs.yaml`).

**A hardware watchdog.** The application software must kick the watchdog periodically; if it does not, the watchdog resets the OBC. The configuration sets the timeout to 30 ticks of the 1 Hz simulator clock, that is 30 s (`obdh.yaml watchdog_period_ticks`, `mission.yaml sim_tick_hz`); manual 04 §2.2 gives 10 s. The series baseline uses the configuration value and treats the manual's figure as a documented mismatch; Chapter 4 analyses both.

**A dual CAN bus.** CAN-A and CAN-B connect the OBC to every subsystem and carry identical traffic. When one bus shows errors beyond a threshold, the OBC isolates it and continues on the other; if both fail, the OBC can no longer command any subsystem and the on-board rule `obdh.can_bus_status < 1` declares a spacecraft emergency (`manual/04_obdh.md` §3.6; `subsystems/fdir.yaml`). The configuration does not give a bit rate; this book uses 1 Mbit/s [EXTENSION E6].

**Single points of failure.** A single point of failure is an item whose failure alone causes loss of the function. Redundancy removes most of them from EOSAT-1's data handling, but not all. Reading the description above with that question in mind gives at least four candidates, and Figure 2.3 in the next chapter marks them:

1. *The `obc` power line.* Both units hang from line 0. A short on the line, or a failure of the switch or fuse that feeds it, removes both OBCs at once.
2. *The unit-selection logic.* Something decides which OBC is powered. If that circuit fails with neither unit selected, or with both, redundancy is lost. Chapter 2 shows that a selection circuit with one-twentieth of the OBC's failure rate roughly doubles the probability of losing the pair over three years.
3. *A shared watchdog.* If one watchdog serves both units and fails in the asserted state, it holds both in reset.
4. *A common-mode bus fault.* A node that drives both CAN buses dominant at once (for example a faulty transceiver pair in one subsystem) blocks both buses. The isolation logic in the OBC cannot cure a fault that sits outside it.

Identifying these does not make the design wrong. It tells the reliability analysis what to model and tells the designers where a second look is worth the effort; each item becomes a line in the failure modes and effects analysis of Chapter 13.

**The boot loader and the operator's view.** A point that confuses new operators is that the OBC mode parameter (`obc_mode`, 0x0300) does not say which software is running. The boot loader reports mode 1 (SAFE) after a reboot, and only the software-image indicator `sw_image` (0x0311) distinguishes boot loader (0) from application (1); boot progress is in `boot_state` (0x0A15) (`manual/04_obdh.md` §3). The hardware reason is that the boot loader cannot know what mode the spacecraft should be in; it can only report that it is running and wait. Volume O1 Chapter 18 gives the operations side in its bootloader recovery card (CTG-021).

### 1.3.2 Telemetry and telecommand paths seen from the hardware

Seen from the board, a telecommand arrives as a stream of bits from the transceiver, is assembled into a transfer frame, checked, and turned into packets that the software dispatches. In the boot loader, only a restricted command set is accepted (boot the application, reboot, switch unit, select bus, inhibit boot, clear the reboot counter, a diagnostic, time set, parameter get and set, the first-contact power and antenna commands); all others are rejected with failure code 0x0006 (`manual/04_obdh.md` §3.2). That list is the hardware designer's minimum: whatever fails in the application, these commands must reach the boot loader.

Telemetry flows the other way. Table 1.2 lists the eleven housekeeping structures of `telemetry/hk_structures.yaml` with the size of each packet on the wire. Each packet carries 19 octets of overhead: a 6-octet primary header [CCSDS-133.0-B-2], a 9-octet PUS secondary header holding a 6-octet time field, a 2-octet structure identifier (SID) and a 2-octet CRC (`smo_common/protocol/ecss_packet.py`, `smo_common/telemetry/tm_builder.py`). The largest packet, SID 2 AOCS, comes to 153 octets, the length the simulator's own packet builder produces (Chapter 5 §5.3.1). The comment that sizes the housekeeping store in `mcs/pus_services.yaml` still quotes 152 octets; Chapter 5 records the difference as finding S6-DR-10.

**Table 1.2** — EOSAT-1 housekeeping structures: interval, parameter count, data octets, packet octets and bit rate. Computed by `analysis/ch01_hk_data_rate.py` from `telemetry/hk_structures.yaml`.

| SID | Structure | Interval (s) | Parameters | Data (octets) | Packet (octets) | Rate (bit/s) |
|---|---|---|---|---|---|---|
| 1 | EPS | 1 | 52 | 86 | 105 | 840.0 |
| 8 | EPS Power Management | 8 | 15 | 27 | 46 | 46.0 |
| 2 | AOCS | 4 | 76 | 134 | 153 | 306.0 |
| 3 | TCS | 60 | 18 | 31 | 50 | 6.7 |
| 4 | Platform | 8 | 36 | 69 | 88 | 88.0 |
| 5 | Payload | 8 | 29 | 56 | 75 | 75.0 |
| 6 | TTC | 8 | 25 | 47 | 66 | 66.0 |
| 7 | AOCS determination | 4 | 42 | 82 | 101 | 202.0 |
| 9 | Propulsion | 8 | 24 | 44 | 63 | 63.0 |
| 11 | Beacon | 30 | 7 | 10 | 29 | 7.7 |
| 12 | GPS navigation | 8 | 12 | 40 | 59 | 59.0 |
| | **All structures** | | | | | **1759.4** |

*[Source: `telemetry/hk_structures.yaml`; packet overhead from `smo_common/protocol/ecss_packet.py` and `smo_common/telemetry/tm_builder.py`.]*

With every structure enabled, the OBC generates 1 759.4 bit/s of housekeeping, or 19.00 MB per day. A second route gives the same figure: the structures produce 198 720 packets a day with a mean size of 95.6 octets. After separation only SIDs 1 and 11 are enabled (`simulation.yaml default_enabled_sids`), which gives 847.7 bit/s; the rest are switched on during commissioning.

Manual 04 §5 describes the same telemetry differently, as one rate per mode: 1 Hz packets of 256 octets in NOMINAL, 0.1 Hz packets of 128 octets in SAFE and 0.01 Hz packets of 64 octets in the boot loader. Those figures give 2 048.0 bit/s, 102.4 bit/s and 5.1 bit/s, or 22.12 MB, 1.11 MB and 0.06 MB per day. The NOMINAL figure is within 16 % of the configuration's total, so the manual's table works as a sizing summary.

The boot loader line is a different matter. The configuration's beacon (SID 11) is a 29-octet packet every 30 s, and its comment explains why: at the 1 kbit/s beacon rate, 30 s gives an operator 10 to 16 beacons in a typical pass while keeping the transmitter duty cycle low (`telemetry/hk_structures.yaml`). The manual's 0.01 Hz and 64 octets differ by a factor of 3.33 in rate and 2.2 in size. An operator planning a first-contact pass from the manual would expect about five beacons in an eight-minute pass; the spacecraft as configured sends sixteen. This is recorded as design-review finding **S6-DR-01**.

> **S6-DR-01. Boot-loader beacon rate and size differ between manual 04 and the configuration.** Manual 04 §3.2 and §5: 0.01 Hz, 64 octets. `hk_structures.yaml` SID 11: 30 s, 29 octets (7 parameters). *Options:* (a) correct manual 04 to the configuration, which carries the documented rationale; (b) change the configuration to the manual, which triples the beacon interval in the mode where power is scarcest and removes the PA-status parameter. *Recommendation:* (a). *Analysis:* `analysis/ch01_hk_data_rate.py`.

### 1.3.3 Worked example 1.1: requirements flow for the OBC

This example derives six hardware requirements for EOSAT-1's OBC from mission-level inputs, checks each against the design as configured, and assigns a verification method. It is the pattern that a Phase B team follows to produce the OBC requirements specification and its verification matrix.

**Inputs.**

- Housekeeping definition: Table 1.2 (`telemetry/hk_structures.yaml`); manual 04 §5 mode rates.
- Processor and memory: manual 04 §2.1 (LEON3-FT at 80 MHz, 256 MB EDAC RAM, 2 GB flash); GR712RC at 1.25 DMIPS per MHz per core [ESA-uP] [EXTENSION E1]; `obdh.yaml cpu_baseline_pct` 35 %; CPU limits yellow 85 %, red 98 % (`mcs/limits.yaml`, manual 04 §7).
- Storage: HK store of 18 000 packets in 4 MiB (`mcs/pus_services.yaml`); longest gap between contacts 79.3 min (O1 `NUMBER_LOG.md`).
- Time: oscillator 12 ppm nominal (`obdh.yaml clock_drift_ppm_nominal`); clock event threshold 1.0 s (`obdh.yaml clock_jump_event_threshold_s`).
- Lifetime and environment: design life 3 years (`eps.yaml`); mission dose 2 to 6 krad(Si) behind 2 to 3 mm of aluminium, interim figure from D1 Chapter 12 [EXTENSION E4]; board temperature limits red −20 °C and +70 °C (`mcs/limits.yaml` 0x0406), FDIR trip at 65 °C (`fdir.yaml`).
- Fault management: on-board rules in `fdir.yaml`; watchdog 30 s (`obdh.yaml`).

**Method.** For each requirement source of §1.2.1, state the mission need, convert it into a measurable property of the OBC hardware, set the threshold with a stated margin, compute the value the configured design achieves, and choose the verification method from §1.2.2.

**Step 1: throughput.** The mission need is that the OBC runs the full application, including the attitude control loop, in every mode, with room for software growth during the mission. The measurable property is CPU load. The configuration's baseline load is 35 %; with one GR712RC core at 80 MHz rated at 100 DMIPS, that is 35 DMIPS of demand (`analysis/ch03_cpu_budget.py`). A design target of 50 % at the preliminary design review leaves room for the growth that every flight software sees; this book uses 50 % as an assumption pending the author's margin policy. Chapter 3 shows that the EMERGENCY mode, at 55 %, exceeds that target.

> **R-OBC-01.** The OBC shall execute the flight application with a CPU load not exceeding 50 % in NOMINAL mode and 85 % in any mode, measured over any 10 s window. *Achieved by the configured design:* 35 % NOMINAL, 55 % EMERGENCY. *Verification:* analysis (Chapter 3 budget) at PDR; test on the engineering model with flight software at CDR.

**Step 2: storage.** The mission need is that no housekeeping is lost between two contacts. The measurable property is the time the HK store can hold telemetry before it starts to overwrite (it is circular). With all eleven structures enabled, the beacon included, the OBC generates 2.300 packets per second, so the 18 000-packet store holds 2.17 h (130 min) of history and uses 1.64 MiB of its 4 MiB partition. The longest contact gap is 79.3 min, so the store covers it by a factor of 1.64. The 4 MiB partition has room for 18 000 of the largest packet, as the configuration's comment intends.

> **R-OBC-02.** The OBC shall store all enabled housekeeping packets generated during the longest interval between ground contacts, 79.3 min, plus a margin of 50 %. *Achieved:* 130 min of history with all structures enabled (factor 1.64). *Verification:* review of design (memory map and store sizing); test (store fill and wrap in a hardware-in-the-loop run).

**Step 3: availability.** The mission need is that the spacecraft remains commandable for its design life. Two measurable properties follow: the probability that at least one OBC works at the end of life, and the time it takes the OBC to recover from a single transient fault. Chapter 2 computes the first: with an assumed active failure rate of 2 000 FIT per unit, a dormant factor of 0.1 and a switching success of 0.99, the cold-redundant pair reaches 0.99804 at three years (`analysis/ch02_redundancy.py`). Chapter 4 computes the second: a hung application is reset by the watchdog and back in 40 s with the configured 30 s timeout (`analysis/ch04_boot_timeline.py`).

> **R-OBC-03.** The probability that at least one OBC performs the data handling function at the end of the three-year design life shall be at least 0.99. After a transient fault that stops the application, the OBC shall return to the application without ground action within 60 s. *Achieved:* 0.99804 with the assumed 2 000 FIT, and 0.99706 with the parts-count rate of 2 528 FIT from Chapter 13; 40 s on the OBC model, which the integrated simulator does not yet reproduce (S6-DR-20, Chapter 14). *Verification:* analysis (reliability model, Chapter 2 and Chapter 13); test (watchdog and auto-boot demonstrated on the engineering model, Chapter 14).

**Step 4: time accuracy.** The mission need is that every packet and every image carries a time tag accurate enough for operations and for geolocation. Chapter 9 derives the geolocation requirement; for this chapter the operational threshold is the configuration's 1.0 s clock-event threshold. A 12 ppm oscillator gains 1.037 s per day and reaches 1 s after 23.1 h, so either GPS discipline or a ground synchronisation at least once a day is needed.

> **R-OBC-04.** The on-board time shall stay within 1.0 s of the reference time scale, with GPS discipline available or with ground synchronisation at intervals not exceeding 23 h. The oscillator frequency offset shall not exceed 12 ppm nominal. *Achieved:* 23.1 h to 1 s at 12 ppm. *Verification:* analysis (drift budget, Chapter 9); test (oscillator characterisation over temperature; clock correlation in the system test).

**Step 5: total ionising dose.** The mission need is that no part on the OBC degrades out of specification within the design life. The interim mission dose of 2 to 6 krad(Si), with the radiation design margin of 2 that this book adopts under ECSS-E-ST-10-12C, sets a part-level requirement of at least 12 krad(Si) [EXTENSION E4] [ECSS-E-ST-10-12C]. The GR712RC is rated at 300 krad(Si), a margin of 50 on the upper dose; the oscillator, the CAN transceivers and the regulators drive the requirement. The interim value is kept here because the chapters that follow trace back to it; Chapter 7 replaces the interim dose with the three-year dose–depth curve (6.82 krad(Si) behind 2.5 mm of aluminium) and proposes raising the requirement to at least 14 krad(Si) (finding S6-DR-12).

> **R-OBC-05.** Every EEE part on the OBC board shall tolerate a total ionising dose of at least 12 krad(Si) without parametric failure, demonstrated by test data on the part type or the procured lot. *Achieved:* processor 300 krad(Si); other parts to be shown. *Verification:* review of design (radiation data review per ECSS-Q-ST-60-15C [ECSS-Q-ST-60-15C-R1]); analysis (mission dose from a dose–depth curve, Chapter 7).

**Step 6: temperature.** The mission need is that the OBC works across the board temperatures the thermal design produces. The ground limits for the OBC board are −20 °C and +70 °C red, −10 °C and +60 °C yellow (`mcs/limits.yaml`), and the on-board rule sends the OBC to safe mode at 65 °C. These values disagree with the file that owns the OBC hot limit: by the author's ruling of 15 December 2026 that file is `tcs.yaml`, which warns at +50 °C and sets the limit at +60 °C (S2-DR-21). R-OBC-06 below was written against the +70 °C red value and is left as written; it covers the owning limit with 10 K to spare. The hardware requirement must cover the red range with the acceptance and qualification margins that Chapter 14 applies.

> **R-OBC-06.** The OBC shall meet its performance requirements over a board temperature range of −20 °C to +70 °C, and survive non-operating from −30 °C to +80 °C. *Achieved:* to be shown by test. *Verification:* test (thermal vacuum and thermal cycling at unit level, Chapter 14).

The survival range in R-OBC-06 is an assumption of this example, set 10 K outside the operating range; volume S2, *Spacecraft Thermal Control*, owns the board temperature predictions that would confirm it.

**Result.** Table 1.3 collects the six requirements into a verification matrix.

**Table 1.3** — Verification matrix for the six OBC hardware requirements of Worked example 1.1 (T test, A analysis, R review of design, I inspection).

| ID | Requirement (short form) | Value achieved | Method | Level, stage | Evidence |
|---|---|---|---|---|---|
| R-OBC-01 | CPU load ≤ 50 % NOMINAL, ≤ 85 % any mode | 35 % / 55 % | A, T | Unit; qualification | CPU budget (Ch 3); EM load test (Ch 14) |
| R-OBC-02 | HK store ≥ 1.5 × longest contact gap | 130 min vs 119 min needed | R, T | Unit; qualification | Memory map (Ch 5); HIL store test |
| R-OBC-03 | P(OBC available, 3 yr) ≥ 0.99; recovery ≤ 60 s | 0.99804 (0.99706 at the Chapter 13 rate); 40 s on the OBC model (S6-DR-20) | A, T | Subsystem; qualification | Reliability model (Ch 2, 13); watchdog test (Ch 14) |
| R-OBC-04 | Time within 1.0 s; sync ≤ 23 h or GPS | 23.1 h to 1 s | A, T | Subsystem; qualification and in-orbit | Clock budget (Ch 9); correlation test |
| R-OBC-05 | Parts TID ≥ 12 krad(Si) (≥ 14 proposed, S6-DR-12) | processor 300 krad(Si) | R, A | Part, unit; qualification | Radiation data review (Ch 7, 13) |
| R-OBC-06 | Operate −20 to +70 °C board | to be tested | T | Unit; qualification and acceptance | TV and thermal-cycling reports (Ch 14) |

**Sanity checks.** The storage figure was computed two ways: packets per second from the intervals, and the byte count used against the 4 MiB partition; both are consistent, and the 18 000 × 153-octet worst case (2.75 MB) also fits the partition. The CPU demand is checked against the yellow limit in absolute terms: 85 DMIPS of allowed load against 35 DMIPS of demand is a ratio of 2.43, the same as the 143 % growth allowance computed from percentages. The time figure is checked by stepping the simulator's own clock rule for 86 400 one-second ticks, which gives the same 1.037 s per day (NUMBERS.md H1a).

The requirements are hardware requirements, but several of them (throughput, recovery time, storage) can only be closed with the flight software present; S6 and S7 therefore share the engineering model. R-OBC-03's reliability figure rests on assumed failure rates; its value lies in the comparison between architectures that Chapter 2 makes, and it will change when the parts-count analysis of Chapter 13 replaces the assumption.

---

## 1.4 The standards map

A computer for a European-led small mission is designed, built and verified under the ECSS system, with CCSDS recommendations for the data formats it exchanges with the ground. NASA missions use their own standards for the same purposes, and many CubeSat teams borrow from both. Table 1.4 maps the families an OBC designer meets, with the documents this book cites and their NASA counterparts. Where no single NASA document plays the same role, the table says so; it does not force a match.

**Table 1.4** — Standards that govern OBC hardware, the documents this book cites, and NASA counterparts.

| ECSS family | Scope for the OBC | Documents cited in S6 | NASA or other counterpart cited in S6 |
|---|---|---|---|
| E-10 (system engineering, environment) | Verification methods; space environment; radiation effects calculation and margins | ECSS-E-ST-10-02C Rev.1 [ECSS-E-ST-10-02C-R1]; ECSS-E-ST-10-04C Rev.1 [ECSS-E-ST-10-04C-R1]; ECSS-E-ST-10-12C [ECSS-E-ST-10-12C]; ECSS-E-HB-10-12A [ECSS-E-HB-10-12A] | Radiation: NEPP introductory material [LaBel-RE101]; testing: GSFC-STD-7000B (GEVS) [GEVS-B] |
| E-20 (electrical and electronic) | ASIC, FPGA and IP-core engineering; EMC; radiation mitigation in ASICs and FPGAs | ECSS-E-ST-20-40C [ECSS-E-ST-20-40C]; ECSS-E-HB-20-40A [ECSS-E-HB-20-40A]; ECSS-E-ST-20-07C Rev.2 [ECSS-E-ST-20-07C-R2] | No single NASA counterpart cited; Chapters 10 to 12 apply the ECSS documents directly |
| E-50 (communications) | On-board buses: CAN, SpaceWire, RMAP | ECSS-E-ST-50-15C [ECSS-E-ST-50-15C]; ECSS-E-ST-50-12C Rev.1 [ECSS-E-ST-50-12C-R1]; ECSS-E-ST-50-52C [ECSS-E-ST-50-52C] | Same documents used directly; I²C and RS-422 from manufacturer documents [NXP-UM10204], [TI-SLLA070D] |
| E-70 (ground systems and operations) | Packet utilisation: telecommand, telemetry, memory management, time, storage services | ECSS-E-ST-70-41C [ECSS-E-ST-70-41C] | Applied directly where PUS is used |
| Q-30 (dependability) | Derating of EEE components | ECSS-Q-ST-30-11C Rev.2 [ECSS-Q-ST-30-11C-R2] | EEE-INST-002 [EEE-INST-002]; reliability prediction MIL-HDBK-217F [MIL-HDBK-217F] |
| Q-60 (EEE components) | Radiation hardness assurance; ASIC, FPGA and IP-core product assurance | ECSS-Q-ST-60-15C Rev.1 [ECSS-Q-ST-60-15C-R1]; ECSS-Q-ST-60-03C [ECSS-Q-ST-60-03C] | NASA-STD-8739.10 parts assurance [NASA-STD-8739.10]; EEE-INST-002 screening and qualification |
| Q-70 (materials, processes) | Printed circuit board design rules; assembly workmanship | ECSS-Q-ST-70-12C Rev.1 [ECSS-Q-ST-70-12C-R1]; ECSS-Q-ST-70-61C [ECSS-Q-ST-70-61C] | NASA-STD-8739.6B workmanship [NASA-STD-8739.6B] |
| CCSDS (not ECSS) | Packet format; time codes | CCSDS 133.0-B-2 [CCSDS-133.0-B-2]; CCSDS 301.0-B-4 [CCSDS-301.0-B-4] | CCSDS recommendations are agency-neutral and NASA applies them directly |

The E documents say what to build and how to verify it, while the Q documents say how to assure the parts, materials and processes; a complete OBC programme needs both. The CCSDS recommendations define the formats that the OBC and the ground must share (the space packet, the time code); the ECSS PUS standard defines the services built on those packets. Several standards in the table were revised in 2023 and 2025 (ECSS-E-ST-20-40C and ECSS-Q-ST-60-03C replaced ECSS-Q-ST-60-02C in 2023 [ECSS-Q-ST-60-02C]; ECSS-Q-ST-60-15C and ECSS-Q-ST-70-12C reached Rev.1 in 2025). Older programmes and data packs cite the superseded versions, and a design review must check which issue a contract invokes.

CubeSat projects rarely invoke the full ECSS system. The NASA CubeSat Launch Initiative's *CubeSat 101* describes a lighter development flow suited to first-time teams [CubeSat101], and the NASA state-of-the-art survey notes that small-spacecraft avionics commonly combine commercial processors and memory with radiation-hardened supporting functions such as error-correcting codes, watchdog timers and scrubbing [NASA-SOA-AVIONICS] (§8.2.1). The standards still apply as a source of methods: a team that does not invoke ECSS-E-ST-10-12C can still use its margin policy, and a team that does not invoke ECSS-Q-ST-30-11C can still derate its parts by it.

*[Source: NASA SST-SOA, "Small Spacecraft Avionics", §8.2.1.]*

---

## 1.5 How this book uses the simulator and the C2O tools

EOSAT-1 exists as an open simulator in the `sim/` directory of the C2O repository. Its OBC model (`obdh_basic.py`) implements the modes, the boot loader and application images, the boot integrity check, the watchdog, cold-redundant switchover, the dual CAN bus with isolation, memory segments, single-event upset counting, memory scrubbing, CPU load, and an on-board clock with drift, GPS discipline and holdover. Every chapter of this book uses the simulator in one of three ways.

- **As the definition of EOSAT-1.** Values come from the configuration files and the manuals, never from memory. Where the two disagree, the book says so and uses the value the series baseline adopts.
- **As a check.** Chapter 4 runs the simulator's own OBC model with an injected crash and compares its recovery time with the hand-built timeline. Chapter 9 steps the simulator's clock rule to check the drift analysis.
- **As a training rate, stated as such.** Some simulator behaviours are deliberate training simplifications. The single-event upset rate of about 13 upsets a day, drawn uniformly in time, is one: Chapter 7 shows where a physical rate comes from and how it compares.

The C2O repository also plans a set of engineering tools under `tools/` (MIT licence). Three are proposed for this volume: `seu-scrub` (upset rates and memory reliability with scrubbing), `obc-budget` (CPU, memory, bus and clock budgets) and `fpga-lab` (open-toolchain HDL examples with fault injection). At the time of writing the tool map lists them as planned and none is built (`tools/TOOL_MAP.md`), so every number in Chapters 1 to 4 comes from a script in this volume's `analysis/` folder, written for the purpose and run to produce the values printed. The scripts read the EOSAT-1 configuration directly, label every assumption, and print an independent check beside each result; `analysis/NUMBERS_ch01.md` and its companions list every number with its script and check. When the tools exist, the worked examples will be rerun through them and Appendix C will hold their validation cases.

A reader can reproduce every figure in this chapter with:

```
python3 books/S6-onboard-computers-fpgas/analysis/ch01_hk_data_rate.py
python3 books/S6-onboard-computers-fpgas/figures/scripts/fig_S6_01_2_obc_context.py
python3 books/S6-onboard-computers-fpgas/figures/scripts/fig_S6_01_1_function_map.py
```

---

## Summary

The OBC decodes and executes telecommands, formats and stores telemetry, keeps time, runs control loops and autonomy, and detects and recovers from faults, on timescales from nanoseconds to years. Functions that must work when the processor is not running correctly (reset, watchdog, error correction, boot image selection) live in hardware or write-protected firmware; functions that evolve with operations live in flight software, which volume S7 covers. OBC requirements come from the payload data path, the control loops, the operations concept, the lifetime and the environment, and each must be paired with a verification method from the four ECSS defines.

EOSAT-1's data handling subsystem is a cold-redundant pair of LEON3-FT computers (a GR712RC in this book) on an unswitchable power line, with a hardware watchdog and a dual CAN bus. Its housekeeping amounts to 1 759.4 bit/s with all structures enabled, and its 18 000-packet store holds 130 minutes of history against a 79.3-minute longest contact gap. Worked example 1.1 turned the mission inputs into six verifiable requirements on throughput, storage, availability, time, dose and temperature, and showed which ones the configured design already meets. The data handling subsystem retains single points of failure in the shared power line, the unit-selection logic, any shared watchdog and common-mode bus faults. The manual and the configuration disagree on the boot loader beacon (finding S6-DR-01), on the watchdog timeout and on the clock drift; the configuration values are used throughout.

---

## Problems

**1.1** Using the mode table of manual 04 §5, compute the housekeeping volume per day in NOMINAL and in SAFE mode. Compare the NOMINAL figure with the total for all structures in Table 1.2.
*Answer:* NOMINAL 22.12 MB/day; SAFE 1.11 MB/day; Table 1.2 gives 19.00 MB/day, so the manual's NOMINAL figure is 16 % higher.

**1.2** Allocate each function to hardware, boot firmware or flight software, and give a one-line reason: (a) detection of a double-bit error in SDRAM; (b) the decision to switch to safe mode after an over-temperature; (c) acceptance of a new application image when the application is corrupt; (d) the 1 Hz sampling of the battery voltage; (e) holding the processor in reset until the supply rails are within tolerance; (f) the time tag on a housekeeping packet; (g) recovery from an I²C bus held low by a slave; (h) the CRC check of a telecommand frame while the application is running.
*Answer:* (a) hardware (memory controller, must act per access); (b) flight software (rule set changes in operations); (c) boot firmware (must work with the application broken); (d) flight software, using hardware bus controllers; (e) hardware (reset supervisor); (f) hardware counter read by software; (g) software-driven recovery sequence on a hardware controller (Chapter 6); (h) hardware or firmware decoder, so that it also works in the boot loader.

**1.3** EOSAT-1's TCS structure (SID 3) is sent every 60 s. If the thermal engineers ask for it every 8 s, what is its new bit rate and the new total for all structures?
*Answer:* 50.0 bit/s instead of 6.7 bit/s; total 1 802.7 bit/s.

**1.4** The attitude engineers ask for SIDs 2 and 7 every 2 s instead of 4 s. With all application structures enabled, how many hours of history does the 18 000-packet HK store hold? Does it still meet R-OBC-02?
*Answer:* 2.767 packets/s, 1.81 h (109 min); R-OBC-02 needs 1.5 × 79.3 = 119 min, so it no longer does.

**1.5** Sketch a single-string OBC (one processor, one power line, one CAN bus, one watchdog) and list its single points of failure. Then list which of them EOSAT-1's design removes and which remain.
*Answer:* Single string: processor, memory, oscillator, power line, regulator, watchdog, bus interface, bus harness. EOSAT-1 removes the processor board items (by the A/B pair) and the bus (by CAN-A/B); the shared power line, the selection logic, a shared watchdog and common-mode bus faults remain (§1.3.1).

**1.6** Give the NASA counterpart cited in this book for each of ECSS-Q-ST-30-11C, ECSS-Q-ST-70-61C and ECSS-Q-ST-60-15C (parts assurance aspect), and say which of the ECSS families of Table 1.4 has no single NASA counterpart cited.
*Answer:* EEE-INST-002; NASA-STD-8739.6B; NASA-STD-8739.10 (with EEE-INST-002); E-20 (ECSS-E-ST-20-40C) has none cited.

**1.7** How many beacon packets does an operator receive in an eight-minute pass with the configured beacon, and how many would the manual's rate give? Why does this matter for first-contact planning?
*Answer:* 16 with the 30 s beacon; 4.8 (four or five) at 0.01 Hz. The pass plan's go/no-go criteria for confirming the OBC is alive depend on the number of beacons expected (S6-DR-01).

**1.8** The oscillator spread is 4 ppm (1σ) around 12 ppm. How long does a unit at +2σ take to drift 1 s from a ground synchronisation, and what does that mean for R-OBC-04?
*Answer:* 20 ppm, 13.9 h. A unit at the edge of the distribution violates a 23 h synchronisation interval; R-OBC-04 should either cap the oscillator offset at 12 ppm by unit selection or set the interval from the worst-case unit (13.9 h).

**1.9** Explain, in terms of the hardware, why EOSAT-1's `obc_mode` parameter reads SAFE after a reboot even though no safe-mode command was sent, and which parameter an operator should read instead.
*Answer:* The boot loader cannot know the commanded mode and sets SAFE as its default; `sw_image` (0x0311) shows whether the boot loader (0) or the application (1) is running, and `boot_state` (0x0A15) shows boot progress.

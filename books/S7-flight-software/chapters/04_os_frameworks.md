# Chapter 4 — Operating Systems, Frameworks and the Boot Chain

> **Recommended background.** Chapter 8 of NASA's *State-of-the-Art Small Spacecraft Technology* (2026) for the survey of real-time operating systems and flight software frameworks; the NASA cFS and F Prime repositories and documentation (Apache-2.0); the RTEMS documentation; Chapters 1 to 3 of this volume. ECSS-E-ST-50-15C (*CANbus extension protocol*) for §4.4. The F Prime guide to developing a device driver and the libcsp documentation for §4.6 to §4.9.

Chapter 3 treated the OBSW as a set of tasks and assumed a scheduler that runs them. This chapter supplies the scheduler and everything around it: the platform on which the tasks run, the framework that gives them a common structure for commands, telemetry, events and health, the boot chain that brings the software up after power-on or a reset and decides which image runs, the code that manages EOSAT-1's redundant computers and buses, and the drivers that speak to the units on those buses. Each choice is made by a trade study with weights fixed before scoring, and each is checked against EOSAT-1's configuration and against the simulator. Running the simulator's boot sequence alongside the manual exposes a disagreement about what happens after a reset, which the chapter presents as a design-review finding because it decides how long the spacecraft spends without attitude control. The last four sections leave EOSAT-1's generic units for the units a team can buy, and show how much of a driver for a purchased unit can be written as data.

## Learning outcomes

By the end of this chapter, you will be able to:

1. Compare bare-metal, RTOS and Linux platforms for an on-board computer against timing, footprint, heritage and licence criteria.
2. Describe the architectures of NASA cFS (software bus, OSAL and PSP, applications) and F Prime (components, ports, topologies) and map EOSAT-1's functions onto each.
3. Design a boot chain with a protected boot loader, two application images and safe recovery.
4. Explain how the OBSW manages redundant units and buses (OBC-A/B, CAN-A/B).
5. Classify the command and telemetry protocol of a purchased unit, define a generic interface for its class and map that interface onto PUS-C services.
6. Separate the part of a unit driver that a data description can generate from the part that must be written by hand, and bridge CSP units into a PUS-C spacecraft.

---

## 4.1 Platform choices

### 4.1.1 Bare metal and cyclic executives

The simplest platform is none: the software owns the processor from reset, configures the hardware itself and runs a main loop or a cyclic executive driven by a timer interrupt (§3.5). There is no kernel to qualify, no context switch overhead, and the timing is set entirely by the code. Small microcontroller-based CubeSat computers often run this way. The costs grow with the software: every driver, every buffer discipline and every timing guarantee is the project's own work, and concurrent activities such as a long memory dump beside a control loop must be broken into slices by hand.

### 4.1.2 Real-time operating systems

An RTOS adds tasks with fixed priorities and pre-emption, synchronisation objects, timers and, usually, a driver model. NASA's survey lists the operating systems flown on small spacecraft and finds RTOSs, FreeRTOS and RTEMS among them, alongside Linux on more capable processors [SOA-2026].

- **FreeRTOS** is a small kernel under the MIT licence: tasks, queues, semaphores, mutexes with priority inheritance, software timers [FREERTOS-BOOK]. It has no driver model or file system of its own and is ported to many microcontrollers; it suits a processor with tens to hundreds of kilobytes of RAM.
- **RTEMS** is a larger RTOS with a POSIX interface beside its classic API, a rate-monotonic manager that schedules and measures periodic tasks, a file system, networking and board support packages for many processors, including the LEON family [RTEMS-DOC]. EOSAT-1's manual names RTEMS as its operating system (`manual/04_obdh.md` §2.1). Gaisler, which makes the LEON3FT devices of extension E-2, distributes RTEMS toolchains and drivers for its processors [GAISLER].
- **Zephyr** and other newer RTOSs appear in NASA's survey as well, with less flight history on space-grade processors than RTEMS [SOA-2026]. Zephyr's position on small spacecraft has grown since. The project released version 4.5.0 on 28 October 2026 [ZEPHYR-REL], its source tree holds drivers for chip-level magnetometers and inertial sensors of the kinds used in CubeSat attitude units, and F Prime lists Zephyr ports for the Raspberry Pi Pico and Pico 2, the PyCubed board and the Teensy 4.1 [FPRIME-PLAT].

### 4.1.3 Linux on payload processors

Linux brings a full operating system: memory protection between processes, mature networking and file systems, every library and language a payload team may want. It needs a memory management unit, tens of megabytes of RAM and a boot time measured in seconds, and its scheduling, even with real-time extensions, has a longer tail of latency than an RTOS. On small spacecraft it is common on payload processors and on combined computers where a separate microcontroller or FPGA holds the hard real-time and safety functions [SOA-2026]. The cFS OSAL supports Linux as well as RTEMS, VxWorks and QNX, so the same applications can run on both [CFS-ETD, OSAL].

> **Worked example 4.1. Platform trade study for the EOSAT-1 OBC**
>
> *Inputs.* The four candidates of §4.1: bare metal, FreeRTOS, RTEMS, Linux. Criteria derived from the requirements of Chapters 1 to 3: timing determinism (the rate groups of E-3 and their RTA); heritage and qualification evidence on LEON3; framework and driver support (cFS and F Prime OSAL support, GRLIB drivers for the CAN and timer cores); footprint and boot time (the boot loader's 10 s CRC window and the 512 KiB image region); licence and reuse cost; team effort and skills; observability and debugging. Weights fixed before scoring: 25, 20, 15, 10, 10, 10 and 10 %.
>
> *Method.* Score each candidate from 1 to 5 on each criterion from the documentation cited in §4.1 (the scores are engineering judgement, labelled as assumptions in `analysis/NUMBERS_ch04.md`); compute weighted sums; test sensitivity by moving each weight by ± 20 % with renormalisation and by drawing 20 000 random weight vectors from a flat Dirichlet distribution.
>
> *Result.* Table 4.1 and Figure 4.1.
>
> **Table 4.1** — Platform trade matrix for the EOSAT-1 OBC (scores 1–5; weights in %).
>
> | Criterion | Weight | Bare metal | FreeRTOS | RTEMS | Linux |
> |---|---|---|---|---|---|
> | Timing determinism | 25 | 5 | 4 | 4 | 2 |
> | Heritage and qualification evidence on LEON3 | 20 | 3 | 2 | 5 | 2 |
> | Framework and driver support | 15 | 1 | 3 | 5 | 4 |
> | Footprint and boot time | 10 | 5 | 5 | 4 | 1 |
> | Licence and reuse cost | 10 | 5 | 5 | 4 | 3 |
> | Team effort and skills | 10 | 2 | 4 | 3 | 4 |
> | Observability and debugging | 10 | 2 | 3 | 4 | 5 |
> | **Weighted score** | 100 | **3.40** | **3.55** | **4.25** | **2.80** |
>
> RTEMS wins with 4.25, 0.70 ahead of FreeRTOS. No single weight change of ± 20 % changes the winner; the smallest lead in those 14 cases is 0.604. Over 20 000 random weight vectors RTEMS wins 74.4 % of draws, FreeRTOS 20.1 %, bare metal 4.1 % and Linux 1.5 %.
>
> *Check.* With all weights equal, the weighted score reduces to the plain mean of each column (3.286, 3.714, 4.143 and 3.000), as the script confirms; RTEMS still leads.
>
> *Sanity check.* The result agrees with the manual's choice of RTEMS, but the margin comes mainly from two criteria, heritage on LEON3 and framework support. A team that weights timing determinism and team effort above everything (a microcontroller board and no framework) would choose FreeRTOS, which is the 20 % of the random draws.

*[Source: analysis/ch04_platform_trade.py; SOA-2026; FREERTOS-BOOK; RTEMS-DOC; CFS-ETD]*

![Figure 4.1](figures/out/fig_s7_04_1_trade.png)

**Figure 4.1** — Platform trade study for EOSAT-1. Left, weighted scores with the baseline weights. Right, the share of 20 000 random weight vectors (flat Dirichlet) for which each candidate scores highest.

*[Source: analysis/ch04_platform_trade.py; figures/scripts/fig_s7_04_1_trade.py]*

### 4.1.4 Target tiers below the LEON3FT

EOSAT-1's LEON3FT under RTEMS belongs to the agency tradition of radiation-tolerant processors. Most CubeSat computers sit in one of two other tiers, and a team choosing a platform for a smaller spacecraft chooses between them.

- **A microcontroller with an RTOS.** Cortex-M class devices with hundreds of kilobytes to a few megabytes of memory, under FreeRTOS or Zephyr. Open computers in this tier include PyCubed (SAMD51), the PROVES Kit (RP2040, with a published F Prime deployment) and the AcubeSAT on-board computer (SAMV71 under FreeRTOS) [PYCUBED, PROVES, ACUBESAT-OBC].
- **An ARM computer with Linux.** A processor module or system-on-chip with a memory management unit, such as the Octavo module of the OreSat C3 card, which runs Debian [ORESAT-C3]. This is the tier of §4.1.3, used as the main computer.

The frameworks of §4.2 cover the tiers unevenly. F Prime's platform page, read on 12 November 2026, lists Linux on the Raspberry Pi and on x86, VxWorks 7, FreeRTOS on the Feather M4, the Zephyr ports named above and bare metal on the STM32H753; the GR712RC of extension E-2 stands on its list of planned platforms, so an F Prime port to EOSAT-1's processor is project work today [FPRIME-PLAT]. The cFS bundle lists Linux, RTEMS 5 (including a GR712 target) and VxWorks 7, and no microcontroller target [CFS]. Several commercial CubeSat computers are sold with the vendor's own bus firmware and a development kit under the vendor's licence. Where that firmware is closed, the flight software does better to treat the computer as one more unit behind its serial or CSP interface (§4.6) than as a host.

*[Source: FPRIME-PLAT; CFS; PYCUBED; PROVES; ACUBESAT-OBC; ORESAT-C3; GC-SURVEY §9. Versions and platform lists as read on the dates given in SOURCES.md.]*

---

## 4.2 Flight software frameworks

### 4.2.1 Why a framework

Every OBSW needs the same infrastructure: a way to route commands to the code that executes them, to collect telemetry from many producers, to report events, to schedule periodic work, to monitor the health of its own tasks, to load tables and parameters, and to talk to the ground link. A framework provides that infrastructure once, with a fixed pattern for adding mission code. NASA's survey describes frameworks as the means by which small missions reuse the architecture and much of the code of earlier ones, and lists cFS, F Prime, GERICOS, the NanoSat MO Framework, Space ROS and RODOS [SOA-2026]. The benefit is less code to write and test; the cost is learning the framework's patterns, fitting the mission's interface standard (for EOSAT-1, PUS-C) onto the framework's own, and qualifying the framework as reused software (Chapter 2, worked example 2.3).

### 4.2.2 NASA cFS: cFE, OSAL, PSP and the applications

The core Flight System, developed at NASA Goddard and released under the Apache-2.0 licence, is organised in layers [CFS, CFS-TRAIN]. Figure 4.2 shows them.

- The **Operating System Abstraction Layer (OSAL)** gives a single interface to tasks, queues, semaphores, timers and file systems on top of the host operating system [OSAL].
- The **Platform Support Package (PSP)** adapts the software to a particular board: start-up, memory layout, exception handling, the watchdog.
- The **core Flight Executive (cFE)** provides five services: executive services (application start-up and restart, reset logs), event services, time services, table services, and the software bus, a publish-and-subscribe message system in which every message is identified by a message identifier and any application may subscribe to any message.
- **Applications** sit on the software bus. The cFS bundle includes reusable applications, among them command ingest (CI) and telemetry output (TO) for the ground link, a scheduler (SCH), housekeeping (HK), health and safety (HS), limit checker (LC), stored command (SC), memory manager (MM), checksum (CS), data storage (DS), file manager (FM), the CFDP application (CF) and memory dwell (MD) [CFS].

![Figure 4.2](figures/out/fig_s7_04_2_cfs.png)

**Figure 4.2** — Layered architecture of NASA cFS, redrawn: reusable and mission applications on the cFE software bus, the five cFE services, the operating system abstraction layer and platform support package, and the host operating system.

*[Source: CFS; OSAL; CFS-ETD; CFS-TRAIN; figures/scripts/fig_s7_04_2_cfs.py]*

The software bus decouples applications: a producer publishes without knowing who listens, so a new consumer (a store, a monitor) can be added without changing the producer. GSFC reports cFS use on more than 40 missions [CFS-ETD]. The bundle read for this chapter is release v7.0.1, the last full release; a release-candidate tag, v7.0.2rc1, stood on the repository on 9 December 2026 [CFS]. The design suits teams that want many small applications developed and tested separately; the price is a message-passing overhead and a large configuration (message identifiers, pipe depths, table definitions) that must itself be managed as a configuration item.

### 4.2.3 F Prime: components, ports, FPP and rate groups

F Prime (F´), developed at JPL and released under the Apache-2.0 licence, takes a component approach [FPRIME, FPRIME-SSC]. A **component** is a unit of code with typed **ports** through which it connects to others; a **topology** declares the components of a deployment and the connections between their ports. Components are passive (called on the caller's thread), queued, or active (with their own thread and message queue). Commands, telemetry channels, events and parameters are declared per component in the F Prime modelling language (FPP), from which the framework generates the code that dispatches commands, serialises telemetry and stores parameters, and the ground dictionary [FPRIME-UM].

The standard library provides the infrastructure as components. Among those listed in the user manual are a command dispatcher, command sequencers, an event manager, telemetry channel and packetiser components, a parameter database, file uplink and downlink, a health component that pings every active component, rate group components and their driver, a buffer manager, communications queue and framing components, and components for CCSDS space packets, TC and TM framing, CFDP and SDLS [FPRIME-UM]. Rate groups (§3.5) are the scheduling pattern: a rate group driver divides a base tick and calls each rate group, which calls its member components' run ports in order. Figure 4.3 shows a reduced EOSAT-1 topology.

F Prime changes quickly, and component names move between releases. Version 4.0.0 was released in August 2025, and the releases page showed v4.4.2 on 12 November 2026 [FPRIME]. The component names in this chapter and in Table 4.2 were read from the user manual on 1 December 2026 and checked against the repository at its commit of 14 December 2026, where each exists under `Svc/` or `Svc/Ccsds/`. A reader on a later release should repeat that check before relying on the mapping.

![Figure 4.3](figures/out/fig_s7_04_3_fprime.png)

**Figure 4.3** — F Prime topology for a reduced EOSAT-1: the ground link and command path (top), a rate group driver at 2 Hz feeding three rate groups that run the mission components (middle), and the health component that pings active components and kicks the hardware watchdog (bottom). Component names from the F Prime user manual; mission components named for EOSAT-1 functions.

*[Source: FPRIME-UM; extension E-3; figures/scripts/fig_s7_04_3_fprime.py]*

### 4.2.4 Other frameworks

NASA's survey names GERICOS, the NanoSat MO Framework, Space ROS and RODOS among the frameworks used or proposed for small spacecraft [SOA-2026]. This volume does not use them; a reader choosing a framework for a European mission should look at the first two in particular, because they are built around the ECSS and CCSDS service models that EOSAT-1 uses.

Four open projects outside that list matter to a small mission. libcsp, under the MIT licence, implements the CubeSat Space Protocol that many purchased units speak; it is a network library to put under a framework, and §4.9 treats it [LIBCSP]. NOS3, NASA's operational simulator for small satellites, pairs cFS applications with a simulator for each of a set of generic components, and is the open precedent for the simulator stubs of Chapter 15 [NOS3]. The Flight Software Framework (FSFW) of the University of Stuttgart flies on the EIVE CubeSat, whose flight software is published under the Apache-2.0 licence [EIVE]. SUCHAI's flight software (GPL-3.0), in orbit since 2017, runs on Linux and FreeRTOS targets and uses libcsp [SUCHAI]. KubOS, often cited in older CubeSat literature, had no commit after April 2022 in the community fork read for this edition and should be treated as unmaintained; its hardware drivers remain useful reading [KUBOS].

### 4.2.5 Mapping EOSAT-1 services onto cFS and F Prime

Neither cFS nor F Prime implements PUS-C as such. Each has its own command and telemetry formats and its own set of infrastructure functions; some PUS services map cleanly onto those functions, some partly, some not at all. The mapping decides how much adaptation code a PUS mission writes on top of the framework.

> **Worked example 4.2. EOSAT-1 service-to-framework mapping**
>
> *Inputs.* The 15 services of `mcs/pus_services.yaml` and their telecommand counts from `tc_catalog.yaml`; the cFS application list [CFS]; the F Prime component list [FPRIME-UM].
>
> *Method.* For each service, name the cFS element and the F Prime element that implement its function, and grade the fit: full (the element provides the function; only the PUS packet format must be adapted), partial (the element provides part of it, or a different model of it), or gap (the mission must write it). Check that every service appears once.
>
> *Result.* Table 4.2.
>
> **Table 4.2** — EOSAT-1 PUS services mapped onto cFS (bundle v7.0.1) and F Prime (v4 series; component names checked against the repository on 14 December 2026).
>
> | Service | TCs | cFS element | Fit | F Prime element | Fit |
> |---|---|---|---|---|---|
> | S1 verification | 0 | command counters in each app; no TM[1,x] | gap | CmdDispatcher command response status | partial |
> | S2 device access | 49 | inside each app | gap | project driver components | gap |
> | S3 housekeeping | 4 | HK app and per-app HK packets | full | TlmPacketizer, TlmChan | full |
> | S5 events | 2 | cFE event services | full | EventManager | full |
> | S6 memory | 8 | MM and CS | full | none in the standard set | gap |
> | S8 functions | 120 | app commands routed by CI over the bus | full | CmdDispatcher to component commands | full |
> | S9 time | 2 | cFE time services | full | time component (PosixTime, OsTime) | partial |
> | S11 schedule | 6 | SC absolute-time sequences | full | CmdSequencer, FpySequencer with absolute time | full |
> | S12 monitoring | 7 | LC watchpoints | full | none in the standard set | gap |
> | S13 large data | 4 | CF (CFDP) | partial | FileDownlink, FileUplink, CfdpManager | partial |
> | S15 storage | 5 | DS and FM | partial | ComLogger, DpManager | partial |
> | S17 test | 1 | NOOP command of each app | full | CmdDispatcher NO_OP | full |
> | S18 OBCPs | 5 | SC relative-time sequences | partial | CmdSequencer, FpySequencer | partial |
> | S19 event-action | 5 | LC actionpoints starting SC sequences; HS event monitor | partial | none in the standard set | gap |
> | S20 parameters | 2 | cFE table services | partial | PrmDb | full |
>
> cFS: 8 full, 5 partial, 2 gaps (S1, S2), the gaps carrying 49 telecommands. F Prime: 6 full, 5 partial, 4 gaps (S2, S6, S12, S19), carrying 69 telecommands.
>
> *Check.* All 15 configured services appear exactly once in the mapping; the script confirms it.
>
> *Sanity check.* The pattern is what the frameworks' origins predict. cFS grew up on Goddard missions with ground-commanded memory operations and on-board limit checking, so S6 and S12 map fully; F Prime grew up on JPL missions with sequence-driven operations and a parameter database, so S11, S18 and S20 map well and on-board monitoring and memory patching are left to the mission. Neither framework has the PUS request verification service. A PUS mission on either framework writes an S1 layer that turns the framework's command status into TM[1,1] to TM[1,8], and the corresponding failure codes.

*[Source: analysis/ch04_service_map.py; CFS; FPRIME-UM]*

The S1 gap is the most consequential. Request verification is how EOSAT-1's operators know that a command was accepted, started and completed (O1 Chapter 3), and every one of the 220 telecommands depends on it. On cFS it sits naturally in an adaptation of the command ingest application; on F Prime, in a component between the deframer and the command dispatcher that also holds the deferred completion of long commands such as the 10 s boot.

---

## 4.3 The boot chain

### 4.3.1 Boot ROM, boot loader and application

A boot chain is the sequence of programs that runs from reset to the operational software. It must satisfy three conditions: the first program must always run (so it lives in memory that cannot be corrupted in flight), the chain must be able to reach the ground without the operational software (so the spacecraft can be recovered when the application is damaged), and the choice of which application to run must be recoverable from any bad choice.

EOSAT-1's chain has two programs. The boot loader is in PROM, with a second copy in a write-protected region (`memory_map.yaml` `boot_rom`, `boot_backup`); it starts on every power-on and reset, emits the beacon SID 11 on APID 2, accepts the restricted command set of Chapter 1 and, on command or automatically after a reboot, checks the application image and starts it. The application is loaded from flash (`app_a`) and runs on APID 1. The separation of APIDs means the ground knows which program is speaking from the packet header alone.

### 4.3.2 EOSAT-1 boot states and the restricted command set

The manual and the simulator describe the boot with a state variable, `boot_state` (0x0A15): 0, in the boot loader with nothing in progress; 1, verifying the image checksum; 2, application running; 3, last boot failed. The events that mark the transitions are in the event catalogue and the OBDH model: 0x0051 OBC_BOOTLOADER_STARTED, 0x0052 OBC_APPLICATION_BOOTED, 0x0054 OBC_REVERTED_TO_BOOTLOADER, 0x0303 WATCHDOG_TIMEOUT, 0x0305 BOOT_FAILURE and 0x0310 BOOT_COMPLETE (`events/event_catalog.yaml`, `obdh_basic.py`). Figure 4.4 draws the state machine as the manual describes it.

![Figure 4.4](figures/out/fig_s7_04_4_boot.png)

**Figure 4.4** — EOSAT-1 boot state machine as described in `manual/04_obdh.md` §3, with the `boot_state` values and the event identifiers that mark each transition. The locked state after the third consecutive watchdog reset waits for the ground; the simulator implements the transitions differently (finding S7-DR-04).

*[Source: `manual/04_obdh.md` §3; `events/event_catalog.yaml`; `obdh_basic.py`; figures/scripts/fig_s7_04_4_boot.py]*

The manual's rules are these. At first power-on, after the 30 min separation timer, the boot loader starts and does not start the application by itself; the ground commands `OBC_BOOT_APP` (S8 function 55) after checking the beacon. After a reboot, the boot loader starts the application automatically after 10 s unless `OBC_BOOT_INHIBIT` is set. After three consecutive watchdog resets, the OBC stays in the boot loader until the ground intervenes (`manual/04_obdh.md` §3.1, §3.4). The restricted command set is the minimum needed to reach the ground, configure the OBC and start the application: no AOCS, no payload, no stores.

The restricted set has to hold on every path into the OBC, including the autonomous one. The simulator's history records why: an event-action rule with a mis-numbered function dispatched `OBC_BOOT_APP` when the receiver's bit error rate was high at cold start, and booted the application with no operator in the loop. The fix was twofold, correcting the rule and making the autonomous S19 path refuse OBC-critical functions (52, 53, 55 and 56) while the OBC is in the boot loader, and a regression test now checks both (`sim/tests/test_obc_startup_bootloader.py`).

### 4.3.3 Image verification and selection

Before starting the application, the boot loader checks its integrity. EOSAT-1's `boot_state` 1 is described as verifying the image CRC; the simulator models the check as a 10 s window that fails if the image is flagged corrupt, and on failure the OBC stays in the boot loader with `boot_state` 3 and event 0x0305. The configuration provides two image regions, `app_a` (active) and `app_b` (upload target), but no telecommand selects image B. This volume proposes, as extension E-7, a CRC-32 over each image stored in the region's last 4 octets, a service 8 function `OBC_SELECT_IMAGE` (image A or B, critical, accepted in both boot loader and application) and an automatic fallback: if the selected image fails its CRC, the boot loader tries the other and raises an event [EXTENSION E-7]. With both images bad, the boot loader stays in its own state and the spacecraft remains commandable through the restricted set, which is why the restricted set must include memory load for a full image (Problem 4.5 and Chapter 11).

> **Worked example 4.3. EOSAT-1 boot timeline**
>
> *Inputs.* Separation timer 1800 s (`simulation.yaml` `phases.separation_timer_s`); CRC window 10 s (`obdh_basic.py` `boot_app_timer`, manual §3.1); watchdog 30 s (`obdh.yaml`; the manual's 10 s for comparison); three-reset rule (manual §3.4); worst kick interval 1.13 s (worked example 3.3); maximum gap between contacts 79.3 min (O1 NUMBER_LOG).
>
> *Method.* Trace the manual's state machine for each branch and add the times. Then run the simulator: once through its full engine, once with the OBDH model ticked on its own.
>
> *Result.* Table 4.3.
>
> **Table 4.3** — Time from trigger to application running, by branch.
>
> | Branch | Sequence | Time |
> |---|---|---|
> | First boot | separation, 1800 s timer, boot loader; ground sends `OBC_BOOT_APP` at first contact; 10 s CRC | 1800 s to boot loader; application 10 s after the command |
> | Commanded reboot (manual) | boot loader, auto-boot, 10 s CRC | 10 s |
> | Single watchdog reset (manual, 30 s) | hang, up to 1.13 s after last kick plus 30 s, reset, 10 s CRC | 41.13 s |
> | Persistent hang (manual, 30 s) | resets at 31.13, 71.13 and 111.13 s, then locked | locked in boot loader at 111.13 s |
> | Persistent hang (manual's 10 s watchdog) | resets at 11.13, 31.13 and 51.13 s, then locked | locked at 51.13 s |
> | Image CRC failure | detected at 10 s; with E-7 fallback, image B checked for 10 s more | failure reported at 10 s; application at 20 s with fallback |
>
> *Check against the simulator.* Through the full engine, `OBC_BOOT_APP` from the boot loader brings the application up after 10 s, as the table says. After an injected watchdog reset, however, the engine keeps the OBC in the boot loader for all of the next 200 s: no automatic boot happens. Ticking the OBDH model alone, the automatic boot does happen, and with the injected fault repeated at every boot the model reset 28 times in 300 s with no lockout.
>
> *Sanity check.* The manual's figures are internally consistent: the lockout time is three watchdog periods plus two CRC windows plus the initial kick interval. The simulator agrees with the manual only for the commanded boot.

*[Source: analysis/ch04_boot_timeline.py (B1–B4, simulator_check)]*

The simulator check is the reason for running it. The analysis of the manual's state machine is internally correct, and it is wrong about the simulator in two different ways.

> **Design-review finding S7-DR-04. Three different behaviours after an OBC reset.**
>
> *Observation.* (1) The manual (§3.1, §3.4) specifies an automatic application boot 10 s after a reboot unless inhibited, and a lockout in the boot loader after three consecutive watchdog resets. (2) The OBDH model (`obdh_basic.py` `_reboot`) starts the automatic boot after every reboot unless `boot_inhibit` is set and keeps no count of consecutive watchdog resets, so a persistent fault cycles without end: with a 30 s hang each cycle lasts 40 s, 141.7 resets per 94.49 min orbit. (3) The full engine reverts the mission phase to boot-loader operations on any reboot and cancels the pending boot, so the OBC waits for the ground every time; at the worst contact gap that is 79.3 min plus the 10 s CRC window, 4768 s in the boot loader, with no attitude control, no stores and beacon telemetry only.
>
> *Options.* (a) Implement the manual's behaviour in model and engine: automatic boot after a reset, a consecutive-watchdog-reset counter in non-volatile memory cleared after a period of healthy running, lockout at three. (b) Adopt the engine's behaviour as the design and correct the manual: every reset waits for the ground. This is conservative against a boot loop but leaves the spacecraft uncontrolled for up to a contact gap after every single-event reset; S4 and S3 must then show that the attitude and power state survive 79.3 min without the application. (c) Adopt (a) for watchdog and exception resets and (b) for ground-commanded reboots, where the operator is present.
>
> *Recommendation.* (c). A single-event upset that hangs the application then costs 41 s of outage instead of a contact gap; a persistent fault should stop after three attempts with the evidence preserved for the ground; a deliberate reboot should leave the operator in control. The counter needs a defined clearing rule (for example, cleared after 10 min of uninterrupted application running), which is the subtle part of every implementation of this rule.

---

## 4.4 Redundancy management in software

### 4.4.1 Cold-redundant OBCs

EOSAT-1's OBC-B is a cold spare: unpowered until selected, with no shared state. Switching (`OBC_SWITCH_UNIT`, accepted in the boot loader) is a reboot onto the other unit: the simulator's model marks the old unit standby, the new one active, and calls the reboot with cause "switchover", so the new unit starts in its boot loader with the clock back at its epoch and every counter cleared (`obdh_basic.py` `_switchover`). Cold redundancy has the following design consequences.

1. **State that must survive a switch must be outside the OBC.** The mission phase, the boot counters per unit (`boot_count_a`, `boot_count_b`), the time-correlation data and the S15 stores are lost unless held in memory both units can read or reconstructed from the ground. EOSAT-1 tracks boot counts per unit in telemetry (0x0317, 0x0318).
2. **The decision to switch must not depend on the unit being replaced.** A software decision on OBC-A to switch to OBC-B works only for faults that OBC-A can still detect. The independent reconfiguration logic of extension E-1 switches when OBC-A stops servicing the FPGA watchdog, which covers the faults OBC-A cannot report.
3. **The switch must not oscillate.** If OBC-B also fails to start, the logic must not switch back and forth indefinitely; a counter and a rule (stay on the last unit after N attempts, wait for the ground) are needed, as for the boot loop of S7-DR-04.

### 4.4.2 Dual CAN bus and bus isolation

EOSAT-1's subsystems are on two CAN buses carrying identical traffic; if one bus fails (bus-off, stuck dominant), the OBC switches all traffic to the other, and if both fail only OBC-internal functions remain (`manual/04_obdh.md` §3.6). The CAN controller provides the detection: it counts transmit and receive errors and leaves the bus (bus-off) when its transmit error counter exceeds 255, after passing through an error-passive state above 127. ECSS-E-ST-50-15C defines how CAN is used on spacecraft above this physical and data-link layer, including the management of a redundant bus pair [ECSS-CAN].

EOSAT-1 has no higher-layer protocol on its CAN buses in the baseline. The configuration names a dual CAN bus and its two error counters and nothing above the data-link layer, the simulator exchanges parameters between its models without a bus protocol, and S6 leaves the choice of a higher layer to the interface control document (S6 Chapter 6, §6.2.3 and §6.7). ECSS-E-ST-50-15C offers one candidate, a layer based on CANopen, in which the OBC sends a SYNC frame, each node replies with the process data objects (PDOs) that carry its parameters, and service data objects (SDOs) read and write single entries of a node's object dictionary. Whether the standard requires that layer or offers it as an option was not read in the body of the standard for this edition [TO BE CONFIRMED against ECSS-E-ST-50-15C].

**Optional extension: a CANopen layer (not part of the EOSAT-1 baseline).** A project that chose CANopen for boards it designs itself would place three pieces of work in the driver layer of the OBSW.

- **The OBC is the CANopen master.** Its CAN driver produces the SYNC frame on the housekeeping cycle, consumes the nodes' heartbeats and commands the bus selection.
- **PDO mappings are tables.** Which dictionary entries travel in which frame, and in what order, is generated from the same database as the housekeeping structures of Chapter 6, so that a parameter's position in a PDO and its position in a TM[3,25] report come from one source.
- **SDO access is the transport of device access.** A PUS service 2 telecommand addressed to one node becomes an SDO transfer to that node's dictionary, under the same request verification as every other command.

CANopen suits units that a project specifies itself. Purchased CubeSat units with a CAN port speak CSP or a vendor's own framing (§4.6), so a spacecraft assembled from bought units meets CANopen only on the boards it builds.

In software, bus management is a small state machine in the CAN driver, whatever runs above it: monitor the error counters of both controllers (`can_a_errors`, `can_b_errors` in EOSAT-1's telemetry), declare a bus degraded or failed on a threshold, route traffic to the healthy bus, raise an event, and never isolate the last healthy bus autonomously. The simulator models the states OK, degraded and failed per bus and tests reachability of each subsystem on the active bus (`obdh_basic.py` `is_subsystem_reachable`). Problem 4.6 follows a bus-off during a propulsion burn through this logic and the OBCP that runs the burn.

---

## 4.5 Device drivers and the hardware abstraction

The lowest layer of the OBSW is the code that touches registers: the CAN controllers, the UARTs, the timers, the EDAC status registers, the FPGA's frame interface and the watchdog. The practices below keep it manageable.

**One abstraction, one implementation per board.** The cFS PSP and OSAL, and F Prime's driver components behind typed ports, both separate what the software needs (send this CAN frame, read this timer) from how a particular board provides it [OSAL, FPRIME-UM]. EOSAT-1 can then run the same applications on the flight LEON3FT, on an engineering model and on a Linux host connected to the simulator, which is the basis of the software-in-the-loop testing of Chapter 15.

**Drivers own their error handling.** A CAN driver that receives a bus-off interrupt must act within its own code (stop transmitting, raise an event, start the switch-over) and not depend on a higher-level task that may be blocked. The time budget of the interrupt handler belongs in the RTA as a highest-priority sporadic task.

**Registers are configuration.** The FPGA's register map (Chapter 12) and the processor's peripheral addresses are declared once and generated into both the driver headers and the ground database, for the reason Chapter 2 gave for the telemetry database. GRLIB, the open VHDL library that contains the LEON3 and the CAN and SpaceWire cores, documents the register interfaces of its cores and is the reference for drivers on a LEON3 system [GRLIB].

**The unit beyond the bus is a second problem.** The practices above concern the board's own peripherals. Once the CAN controller or the UART works, the software still has to speak each unit's command and telemetry protocol, and on a spacecraft assembled from purchased units that is where most driver code goes. Sections 4.6 to 4.9 treat it.

---

## 4.6 Protocol families of bought units

EOSAT-1's units are generic. The simulator models a power system, a transponder and wheels without any vendor's command set or bus protocol. A team that buys its units meets something different: each unit arrives with its own command and telemetry protocol on I2C, a UART, CAN or SPI, described in an interface control document that often comes only with the purchase. A survey of open drivers and public interface documents, made in December 2026 for the author's GenCube project, sorted the host-facing protocols of CubeSat units into the families of Table 4.4 [GC-SURVEY]. Of the 37 unit families whose framing the survey could confirm from a driver or a document, 26 follow a pattern that a table can describe.

**Table 4.4** — Protocol families of purchased CubeSat units, and what a description of a unit in each family must hold.

| Family | How the host talks to the unit | A description must hold | Where the survey found it |
|---|---|---|---|
| Register map | I2C or SPI: a pointer octet, then fixed-width registers read or written | register address, width, byte order, bit fields, scale factor | chip-level magnetometers and inertial sensors; some power systems and transmitters |
| Binary command and response | I2C: a command octet or short header, then a reply of fixed layout, sometimes with a status octet | command code, argument layout, reply layout, delay before the read, status decoding | power systems, UHF transceivers, antenna release systems, magnetorquer boards, small wheels |
| ASCII text | UART or I2C: a command line built from a template, a reply matched against a pattern | command template, argument formatting, reply pattern, checksum rule | some UHF and S-band radios; GNSS receivers |
| CSP | the unit is a network node, with fixed ports carrying packed structures or a table of typed parameters | node address, port and structure layout, or table and parameter address and type | power systems, radios, cameras and computers from the vendors that grew up around CSP |
| Framed binary serial | UART, RS-422 or RS-485: delimiters or a sync pattern, a length or escape rule, a CRC | delimiter and escape rules, header layout, CRC polynomial, message table | star trackers, larger wheels, GNSS binary messages, integrated ADCS units |
| CANopen object dictionary | CAN: SDO, PDO, heartbeat and SYNC against a dictionary | an electronic data sheet with index, sub-index, type, access and PDO mapping | open designs only (OreSat cards; LibreCube boards with the SpaceCAN variant); no purchased unit |
| Analogue and discrete | an ADC channel, a PWM output, a GPIO pulse | channel, scale formula, pulse timing | analogue sun sensors, photodiodes, torquer rods, burn-wire release circuits |

*[Source: GC-SURVEY §4, read from open drivers and public documents on 15 December 2026; counts are that survey's and depend on which products it treated as separate units.]*

The register-map, command-and-response and analogue families hold 20 of the 37 confirmed entries, and all three reduce to one transaction: write these octets, wait, read a known number of octets, slice the fields. No two vendors in the survey share a command set. Two power systems with the same transport and the same style still differ in codes, units and conversion rules, so the family gives the shape of a driver and nothing of its content. The CSP family carries its own data model, which §4.9 uses. CANopen is the one family with a standard machine-readable device description, and the one family with no purchased CubeSat unit behind it in the survey. That is why EOSAT-1's baseline leaves it out, as S6 does: a CANopen network is a sound choice for boards a project specifies itself, and it does not make a bought radio or star tracker easier to integrate.

A description of a unit needs more than the third column of the table. In the open drivers read for the survey, the items that cost a team time are identity and timing: the bus address and how it is strapped, the gap the unit needs between a command and the read that follows, the minimum gap between commands, the time-out and number of retries, the watchdog period if the unit expects to be serviced, and the checksum rule. Several of these are absent from manuals. One open driver for a power system records in a comment that its inter-command delay was found by test [KUBOS]. A unit description should therefore record, for every value, whether it came from the vendor's document, from another team's driver or from the bench.

**Where the vendor's terms stop an open driver.** The survey met three situations. For some units the command set is public, on the vendor's site or in an openly served ICD, and both a driver and a description of the unit can be published. For others the protocol is public only through open-source drivers that customers wrote; a description can be derived from such a driver under its licence, but the vendor's documents still carry their confidentiality terms, and the vendor should be asked before a project advertises support. For the rest, which include most integrated ADCS units, electric propulsion units and current high-rate radios, the ICD comes on request or under a non-disclosure agreement and no open driver was found. A team that holds such an ICD writes its driver and its unit description privately. The description sits in the team's own repository under the same schema as a public one and is marked private, and only the class-level interface of §4.7 appears in anything the team publishes. Some vendors' general terms require approval before documents are passed on and forbid reverse engineering, so the terms that come with each purchase have to be read before any part of a driver is shared [TO BE CONFIRMED against the supplier's terms for each unit]. L1, *Space Law, Licensing and Export*, treats the export questions that detailed technical data for some units raise; the notice at the front of this book applies to this paragraph.

---

## 4.7 Generic interfaces per unit class

An application that points the spacecraft should ask a wheel for a speed without caring whose wheel it is. That needs an interface defined for each class of unit, which each unit's driver then implements. No published set of class definitions covers CubeSat units. The nearest are the generic components of NOS3, whose wire formats are invented and which therefore serve as class templates [NOS3]; the functional interfaces for star trackers and reaction wheels of ESA's SAVOIR initiative, distributed to ESA member states through its software repository [SAVOIR]; the device virtualisation service of CCSDS SOIS, which defines the mechanism without a catalogue of classes; and the base schema that KubOS asked every hardware service to implement [KUBOS]. The proposal below follows the GenCube survey, which listed for each class what every unit with a readable command set supports [GC-SURVEY].

**A base interface for every unit.** Nearly every unit read offers a liveness check, a reset, a housekeeping request, a status or error word, and some way to send raw octets. The base interface is therefore `ping` (which must exchange octets with the unit, so that it proves the whole path), `reset`, `get_identity` (firmware version, and serial number where offered), `get_status` (a normalised error list beside the raw word), `get_housekeeping`, and `raw` (octets passed through with an expected reply length, for the ground). Servicing a unit's watchdog is common enough to sit in the base as an optional periodic duty. Power state is usually a matter for the power system's output switch and belongs to that class.

**One interface per class.** Table 4.5 gives the common core for the classes a small spacecraft carries.

**Table 4.5** — Common operations and telemetry per unit class. Items that only some units offer stay in a unit-specific extension.

| Class | Common core | Left to the unit's extension |
|---|---|---|
| Power system | switch an output by channel; output states; battery voltage and current; per-output current; solar input voltage and current; regulated rail values; temperatures; reset count and cause | delayed switching, power-point tracking modes, heater control, stored configuration |
| UHF or VHF transceiver | send a frame; count, fetch and acknowledge received frames; beacon on and off with a period; bit rate or mode; supply, temperature and signal-strength telemetry | transparent pipe mode, call-sign setting, Doppler and reflected-power readings |
| S-band transmitter | mode (standby, carrier, modulation); amplifier enable; output power; frequency or channel; modulation and coding; lock and ready flags; temperatures and supply values | buffer counters and test modes; the payload data path is a separate interface, a stream sink with a fill level |
| Reaction wheel | speed reference; torque where supported; measured speed; motor current; status flags; motor power | loop gains, momentum and acceleration modes, bootloader |
| Star tracker | attitude quaternion with validity flag and time tag; set time; standby and tracking modes; temperature | angular rate, star counts, image download, orbit elements for aberration correction |
| GNSS receiver | position and velocity in an Earth-fixed frame with solution status; GPS week and seconds or UTC; satellites used; a pulse-per-second line | raw measurements, selectable message sets, antenna power control |
| Propulsion | state (off, standby, pre-heat, firing, fault); thrust or power set-point; fire for a duration; abort; reservoir and emitter temperatures, voltages, currents, fault word | everything else |
| Camera | configure; capture; list stored images; transfer in blocks with an integrity check; delete; temperature and status | compression, band selection, line timing |

*[Source: GC-SURVEY §7. The propulsion row is inferred from datasheets, since the survey could read no propulsion command set; treat a propulsion driver as hand-written for each vendor until an ICD is in hand.]*

The radio row hides a difference in kind. Some transceivers are frame modems that the OBC polls for received frames; CSP radios are network nodes that deliver packets as they arrive. A generic radio interface needs both shapes, a polled frame queue and a packet callback.

**Mapping onto PUS-C.** The class interface is what the application layer sees. The ground sees PUS services, and the mapping is direct. A unit's housekeeping record becomes a housekeeping structure of service 3, or part of one. Its settable configuration becomes parameters of service 20. Its operations (switch output 4 on, set a wheel speed) become functions of service 8, as EOSAT-1's 120 function telecommands already are. The raw pass-through is service 2, device access, which lets the ground send an octet string that the class interface does not cover, under the same request verification as every other command. With this mapping the database of Chapter 6 gains one block of definitions per unit class. Exchanging a unit for another vendor's unit of the same class changes the extension block and leaves the class block, the procedures written against it and the operators' displays alone.

**What stays specific.** A class interface cannot hide modes, frames or validity. Modes do not map one to one: an integrated ADCS unit in the survey separates its estimation mode from its control mode and expects the host to step through them in order, so "sun pointing" in the class interface is a hand-written sequence in that unit's driver. Frames and signs differ: a quaternion may run from the inertial frame to the sensor frame or the reverse, with the scalar first or last, and a wheel's positive speed is defined against its own mounting. Validity is a decision: each driver has to say which of the unit's status bits make a measurement unusable. These choices belong in the driver, reviewed against the ICD and tested against the unit, and S4, *Attitude Determination and Control*, owns the conventions they must meet.

---

## 4.8 Drivers generated from a unit description

Chapter 6 argues for one database from which the on-board tables and the ground definitions are both generated (§6.7). The same rule applies one level down. A unit's protocol, written once as data, can produce the device manager that speaks it, the housekeeping definition that reports it and the ground database entries that decode it. Written three times by hand, the three drift apart. Vendors work this way themselves: the parameter tables of the CSP family are data by construction, and the survey found one vendor's customer library marked as generated code [GC-SURVEY].

F Prime's device pattern gives the generated code a place to live. A bus driver component per transport implements a shared port interface for I2C, SPI, a GPIO or a byte stream, and a device manager component per unit turns device operations into bus transactions and declares its commands, telemetry channels, events and parameters in FPP; the project's guide builds such a manager for an inertial sensor on I2C [FPRIME-DRV]. A table-driven design replaces the hand-written manager for a simple unit with one generic manager, instantiated once per unit and given that unit's compiled description. Table 4.6 divides a driver into what such a description can supply and what remains code.

**Table 4.6** — What a unit description can generate, and what stays hand-written.

| Table content, generated from the description | Hand-written code |
|---|---|
| register addresses, widths, byte order and bit fields | multi-step transactions outside the named patterns below |
| command codes, argument layouts and reply layouts | mode and state machines: bootloader against application, estimator before controller, standby before thrust |
| scaling to engineering units (linear, polynomial, lookup), with calibration constants per serial number | bulk transfer of files and images, and data paths with flow control |
| ASCII templates and standard checksums | firmware update, which differs for every vendor |
| framing chosen from a short list: delimiters, escapes, a standard CRC | parsers for units that send data unasked, such as GNSS receivers, with resynchronisation |
| delays, time-outs, retry counts, watchdog period | the mapping onto the class interface of §4.7: modes, frames, signs, validity |
| the housekeeping structure, the parameter list and the ground database entries | behaviour the manual does not state and the bench reveals |
| a simulator stub that answers with the described replies (§15.6.5) | |

*[Source: GC-SURVEY §8.1, §8.2.]*

**Named transaction patterns.** Between table content and hand-written code sits a small set of behaviours that recur in every open driver the survey read. A description language that names them lets a generator supply them.

- *Write, then read.* Send the request, wait the stated gap, read a fixed number of octets. This is the default for every telemetry item.
- *Poll until ready.* Send a command, then read a status item until a completion flag is set or the allowed number of reads runs out.
- *Start, wait, fetch.* Start a measurement, wait its stated integration time, read the result.
- *Read, modify, write.* Change some bits of a packed control word without disturbing the others.
- *Arm, then act.* Send the arming command, check the armed flag, send the action, read the verification item; the action is not sent if arming fails.
- *Periodic kick.* Service the unit's watchdog at a stated period.

Anything outside the list is declared as custom in the description and names a hand-written hook, so that the generator knows, and a reviewer can see, where its coverage ends.

Listing 4.1 shows a description in the record format of the GenCube tool [GENCUBE]. The unit is synthetic: its addresses, codes and timing describe no real product, which is also how a course can teach driver work without a vendor's document.

**Listing 4.1** — A unit protocol description for a synthetic two-element antenna release unit (abridged from the GenCube example record `synthetic.cmd-antenna-release`; describes no real product).

```yaml
id: synthetic.cmd-antenna-release
unit_class: antenna_release
family: command_response
transports:
  primary:   {bus: i2c, address: 0x51, speed: {value: 100000, unit: bit/s}}
  redundant: {bus: i2c, address: 0x52, speed: {value: 100000, unit: bit/s}}
framing: {style: none, checksum: none, endian: little}
timing: {min_gap_ms: 10, reply_delay_ms: 5, timeout_ms: 100, retries: 2,
         watchdog_command: kick, watchdog_period_s: 60}
commands:
  arm:    {code: [0x4D], class_op: arm}
  disarm: {code: [0x4C], class_op: disarm}
  deploy: {code: [0x41], class_op: deploy,
           args: [{name: element, type: u8}, {name: burn_time_s, type: u8, unit: s}]}
  kick:   {code: [0x6C], pattern: periodic_kick, class_op: kick_watchdog}
telemetry:
  status:
    request: [0x63]
    reply_len: 2
    fields:
      - {name: armed,            bits: [0, 0], class_field: armed}
      - {name: element_1_stowed, bits: [8, 8], class_field: "element[0].stowed"}
  temperature:
    request: [0x60]
    reply_len: 2
    fields:
      - {name: temperature, type: u16, unit: degC,
         convert: {kind: linear, coefficients: [-50.0, 0.1]}}
patterns:
  - {use: arm_then_act, roles: {arm: arm, act: deploy, verify: status,
                                armed_flag: armed, disarm: disarm}}
  - {use: periodic_kick, roles: {kick: kick}}
```

Every line of the listing is something a hand-written driver would hold as a constant or a few lines of code. The two entries under `patterns` replace the only sequencing this unit needs. Each `class_op` and `class_field` ties a unit-specific item to the antenna-release class, and from those ties come the service 8 functions and the service 3 housekeeping fields of §4.7.

How much of a real driver is table content has been estimated and not yet measured. From the drivers read, the survey judged that for the register-map, command-and-response, ASCII, CSP and analogue families 80 to 90 per cent of a driver's lines are tables written as code, and that framed-serial units and all integrated ADCS, propulsion and imaging units need a hand-written sequencing layer above generated message packing [ASSUMPTION: the survey's judgement from reading drivers; a prototype generator applied to one unit from each of three families would give a measured figure]. Driver sizes in one open attitude-control module, which shares a framing layer between its drivers, give the range: 214 lines for a digital sun sensor and 2 399 for a star tracker [C2A-AOBC].

---

## 4.9 CSP and libcsp

The CubeSat Space Protocol (CSP) is a small network layer that grew up with one family of CubeSat units and is now spoken by units from several vendors. Its open implementation, libcsp, is published under the MIT licence [LIBCSP]. A flight-software engineer meets it as soon as a power system, a radio or a camera from that family is on the bus, whatever framework the OBC runs.

**What it is.** A CSP packet has a short header with source and destination node addresses and source and destination ports, followed by data. In the libcsp source read in December 2026, version 1 of the header gives 5 bits to a node address and 6 to a port, and version 2 widens the address to 14 bits and keeps the 6-bit port [LIBCSP]. Nodes route packets, so the ground station, the OBC and a unit can all be nodes of one network, and the ground can address a unit through the radio. Every node offers a few standard services on reserved ports, among them a ping, an uptime request and a reboot. CSP runs over CAN, with a fragmentation protocol that carries a packet in a series of 8-octet frames; over I2C used as a multi-master bus, since a node transmits whenever it has a packet to send; and over a serial line with KISS framing.

**The parameter table.** Units of the CSP family usually expose their state as a table of typed parameters that a client can list, read and write over the network. In the open libparam library each parameter has a name, a type and an identifier, and carries flags that mark it as configuration, telemetry, a hardware register, an error counter or system information [LIBPARAM]. A parameter table is already the generic telemetry and command interface that §4.7 had to construct for other units: the list is the interface description, and a client can download it from the node. For such a unit the description of §4.8 is an import of the table, and the device manager is one generic component bound to it.

**Bridging to a PUS-C spacecraft.** A PUS-C spacecraft that carries CSP units has to decide how far CSP reaches.

- *CSP stays on board.* The OBC is the only CSP client. A bus driver component wraps libcsp; device managers read the units' parameters into housekeeping structures (service 3) and parameters (service 20), map their operations to functions (service 8) and offer raw CSP transactions through device access (service 2). The ground sees PUS only, and every command passes through one verification service.
- *CSP reaches the ground.* The radio is itself a CSP node and routes packets from the ground to any unit. Commissioning is easier, because the vendor's own tools can talk to the unit in orbit. There are then two command paths, and the direct one bypasses request verification, the on-board schedule and the authentication of Chapter 16.

The first suits an operations concept like EOSAT-1's, in which service 1 reports on every command (O1 Chapter 3). A team that opens the second path for commissioning should state in its operations concept when that path is closed.

**What the ICD must record.** For every CSP node the ICD gives the protocol version; the node address and who assigned it; the transports in use and, on CAN, the bit rate and where the termination sits; the ports the node serves; and the version of its parameter table. The version matters because the two header layouts differ, and mixed-version nodes should be assumed not to interoperate until tested [ASSUMPTION: inferred from the field widths in the libcsp source; no vendor statement was read]. The address matters because vendors' default addresses overlap between product lines, and on some units the I2C address equals the CSP address, which makes a clash electrical as well as logical. S6 owns the electrical side of the same record.

---

## Summary

Bare metal gives the most predictable timing and the least infrastructure; an RTOS adds tasks, priorities, synchronisation and drivers; Linux adds memory protection and a full environment at the cost of footprint, boot time and latency tail. For EOSAT-1 the weighted trade selects RTEMS with 4.25 against 3.55 for FreeRTOS, a result that survives every ± 20 % weight change and wins 74.4 % of random weightings, mainly on heritage on LEON3 and framework support. NASA cFS (layers of OSAL, PSP, cFE services and applications on a software bus) and F Prime (components with typed ports in a topology, generated from FPP, scheduled by rate groups) both supply the infrastructure an OBSW needs. Mapped onto EOSAT-1's 15 PUS services, cFS leaves two gaps (S1, S2) and F Prime four (S2, S6, S12, S19); neither implements PUS request verification.

EOSAT-1's boot chain starts a PROM boot loader on APID 2 with a restricted command set, checks the application image for 10 s and starts it on APID 1. By the manual's rules a single watchdog reset costs 41.13 s and a persistent hang locks the OBC in the boot loader after 111.13 s. The simulator disagrees with the manual and with itself: its OBDH model reboots without limit, and its engine never boots automatically after a reset, which can leave the spacecraft in the boot loader for 4768 s (finding S7-DR-04). Cold-redundant OBCs and dual CAN buses need state held outside the unit, switching decided outside the failing unit, and counters that stop oscillation. The baseline has no higher-layer protocol on the buses; a project that adds CANopen for its own boards gives the OBSW a master role, PDO tables generated from the database and SDO transfers under service 2.

Purchased units bring their own protocols. A December 2026 survey sorted them into register maps, binary command and response, ASCII, CSP, framed binary serial, CANopen and analogue or discrete lines, and found 26 of 37 confirmed unit families describable by a table. A generic interface per unit class, with a base of ping, reset, identity, status, housekeeping and raw access, maps onto PUS services 3, 20, 8 and 2. A unit description can generate layouts, scaling, timing, the housekeeping definition, the ground database entries and a simulator stub; mode machines, bulk transfer, firmware update, stream parsers and the mapping of modes, frames and validity stay hand-written. CSP is a small network layer with an open implementation, and a PUS-C spacecraft that carries CSP units should keep one command path through its verification service.

---

## Problems

**4.1** Repeat the platform trade of worked example 4.1 for a 3U CubeSat with an ARM Cortex-M7 microcontroller (2 MB flash, 1 MB RAM), no framework requirement and a two-person team. Choose and justify weights before scoring. Does the winner change? Test it with ± 20 % weight changes.

**4.2** Write the FPP-style declaration (in prose or pseudo-code) of three F Prime components that would implement EOSAT-1's S17 connection test end to end: the deframer side, a test component and the telemetry side. List their ports and connections.

**4.3** Name the cFS applications that implement equivalents of PUS S3, S11 and S12, and for each describe one behaviour of the PUS service that the cFS application does not provide.

**4.4** Design the boot-loader command set for a new mission from first principles. For each command, give the failure it lets the ground recover from. Compare your set with EOSAT-1's (`manual/04_obdh.md` §3.2) and justify any difference.

**4.5** Under extension E-7, both application images fail their CRC. Trace what the boot loader does, what the ground sees, and how many 512-octet memory loads and how much uplink time are needed to restore one image (NUMBERS H4a, H4c). Which commands must therefore be in the boot-loader set?

**4.6** CAN-A goes bus-off 60 s into a propulsion burn run by OBCP 4. Trace the software response: driver, event, bus switch, effect on the OBCP's next step, and what the ground sees at the next contact. What must the OBCP do if a step's command is lost during the switch?

**4.7** Using worked example 4.3, compute the time from a persistent hang to lockout if the watchdog timeout were 20 s and the CRC window 5 s. What is the outage after a single reset?

**4.8** Under option (b) of finding S7-DR-04, how long can the spacecraft remain in the boot loader after a single-event reset? Which volumes must show that this is survivable, and what must each show?

**4.9** A magnetorquer board is commanded over I2C: a command octet starts a field measurement, the result is fetched with a second command after the integration time, and a third command sets three coil currents for a stated duration. Assign the unit to a family of Table 4.4, list what its description must hold, and name the transaction pattern for the measurement. Which parts of its driver would you still write by hand?

**4.10** For the reaction-wheel class of Table 4.5, write the mapping onto PUS-C: which items become a service 3 structure, which service 20 parameters, which service 8 functions, and what service 2 is for. Then name two things in a specific wheel's driver that the class interface cannot hide.

**4.11** A 3U spacecraft carries a CSP power system, a CSP UHF radio and a PUS-C on-board software. Compare the two bridging options of §4.9 against the threats of Chapter 16 and the verification model of Chapter 6. Which would you fly, and what would you allow during commissioning?

---

## Answers

**4.1** Open answer. With weights favouring footprint, team effort and licence (for example 25, 25, 20, 10, 10, 10), FreeRTOS normally wins on a Cortex-M7; RTEMS loses its heritage advantage, which was specific to LEON3. The sensitivity test should show whether bare metal overtakes FreeRTOS when timing determinism is weighted heavily.

**4.2** Open answer. A deframer passes the TC[17,1] packet to a PUS adaptation component; the test component's command handler emits TM[17,2] through the telemetry path and an S1 completion through the verification component; connections run deframer → command dispatcher → test component → telemetry packetiser → framer.

**4.3** S3: HK app (combines and repackages messages; does not implement PUS structure definition, collection interval change or one-shot report subtypes as such). S11: SC absolute-time sequences (a command table loaded as a whole; PUS insert, delete and time-shift of individual activities must be built on top). S12: LC watchpoints (no PUS check-transition reports TM[12,12] or per-definition enable and disable subtypes without adaptation).

**4.4** Open answer. Expected elements: boot (and select image), reboot, inhibit automatic boot, switch unit, select bus, reset counters, diagnostics and error log, beacon request, connection test, parameter read and write, power, transmitter and antenna for first contact, and memory load and check for image repair. EOSAT-1's set lacks memory load in the boot loader, which Problem 4.5 shows is needed if both images can fail.

**4.5** The boot loader checks the selected image (10 s), fails, checks the other (10 s), fails, raises the boot-failure event, sets `boot_state` 3 and stays on APID 2 with the beacon. Restoring one image takes 1024 MEM_LOAD packets and 1282 s of back-to-back uplink at 4 kbit/s, 2.25 passes of the 570 s longest pass (Chapter 11). MEM_LOAD and MEM_CHECK must therefore be accepted in the boot loader, restricted to the image regions.

**4.6** Open answer. The CAN driver sees the bus-off interrupt, stops transmitting on A, raises an event, sets bus A failed and routes traffic to B; the OBCP's next step goes out on B if the switch completes within the step delay; a command lost during the switch produces an S1 failure for that step, and the OBCP should stop (OBCP_STEP_FAILED) rather than continue a burn sequence with a step missing; the ground sees the event, `can_a_errors`, the active-bus telemetry and the OBCP status.

**4.7** Resets at 21.13, 46.13 and 71.13 s; lockout at 71.13 s. Single reset: 1.13 + 20 + 5 = 26.13 s. (Formula: $\Delta_{kick} + T_{wd}$ for the first reset, plus $T_{CRC} + T_{wd}$ for each further one.)

**4.8** Up to the maximum contact gap plus the CRC window: 4768 s (79.3 min + 10 s). S4 must show that attitude without control from the application (no AOCS in the boot loader) does not lead to an unrecoverable tumble or to loss of power from array pointing; S3 that the battery survives that time with the loads the boot loader leaves on; S2 that the boot-loader thermal state (only hardware thermostats) keeps units within survival limits.

**4.9** Binary command and response. The description holds the I2C address, the three command codes with their argument layouts (three signed currents and a duration), the reply layout and scale of the field measurement, the integration time, the gap before a read, the time-out and retries, and the status decoding. The measurement is the start, wait and fetch pattern of §4.8, or poll until ready if the unit reports completion in a status item. Hand-written: any on-board detumbling mode of the unit, self-test sequencing, and the mapping of its axes and signs onto the spacecraft frame.

**4.10** Service 3: measured speed, motor current, status flags and temperature in a wheel housekeeping structure, one instance per wheel. Service 20: control mode and loop gains where the unit exposes them. Service 8: set speed reference, set torque, motor power on and off, reset. Service 2: raw octets to the unit for anything the class does not cover, such as a vendor diagnostic. Not hidden: the sign of positive speed against the wheel's mounting and the spacecraft axes, and which status bits make the speed measurement invalid; also the bootloader-to-application sequence of a unit that has one.

**4.11** Open answer. Keeping CSP on board gives one authenticated command path, service 1 reports for every command and time-tagged commanding of unit operations through service 11, at the cost of writing device managers before the units can be exercised. Letting CSP reach the ground gives early access with vendor tools and a second path that bypasses SDLS authentication and request verification; a spoofed CSP packet could then switch a power output. A defensible answer flies the first and allows the second only on the ground and, if at all in orbit, behind a radio setting that the PUS path controls and that defaults to closed.

---

## References

Keys refer to `SOURCES.md`, where each entry gives the full citation, URL and date checked.

- [SOA-2026] NASA, *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, 2026, Ch. 8.
- [FREERTOS-BOOK] FreeRTOS project, *FreeRTOS Kernel Book*.
- [RTEMS-DOC] RTEMS Project, *RTEMS documentation*, release 6.3.
- [GAISLER] Frontgrade Gaisler, product overview (GR712RC).
- [GRLIB] Frontgrade Gaisler, *GRLIB IP Library User's Manual*, 2026.3.
- [CFS] NASA GSFC, *core Flight System* bundle repository, v7.0.1 (tag v7.0.2rc1 seen 9 December 2026).
- [CFS-ETD] NASA GSFC, "Core Flight System" capability page.
- [OSAL] NASA, *Operating System Abstraction Layer* repository.
- [CFS-TRAIN] Geist, E., *Core Flight System Training — cFS Draco*, NASA GSFC, 2024.
- [FPRIME] NASA JPL, *F´ flight software framework* repository and releases page (v4.4.2 shown on 12 November 2026; commit of 14 December 2026 read).
- [FPRIME-UM] NASA JPL, *F´ User Manual* (component list checked 2026-12-01).
- [FPRIME-SSC] Bocchino, R. et al., "F Prime: An Open-Source Framework for Small-Scale Flight Software Systems", SmallSat 2018.
- [ECSS-CAN] ECSS-E-ST-50-15C, *CANbus extension protocol*, 1 May 2015.
- [FPRIME-PLAT] NASA JPL, *F´ supported platforms* page, read 12 November 2026.
- [FPRIME-DRV] NASA JPL, *F´ documentation: Develop a Device Driver*, repository copy of 14 December 2026.
- [ZEPHYR-REL] Zephyr Project, *Releases* page (4.5.0, 28 October 2026).
- [LIBCSP] libcsp project, *CubeSat Space Protocol* library, MIT licence, source read 15 December 2026.
- [LIBPARAM] Space Inventor, *libparam* parameter system, MIT licence, repository copy of 31 August 2026.
- [NOS3] NASA, *NASA Operational Simulator for Small Satellites (NOS3)*, repository copy of 30 October 2026.
- [KUBOS] KubOS Preservation Group, *KubOS* (community fork), Apache-2.0, last commit April 2022.
- [EIVE] University of Stuttgart, Institute of Space Systems, *EIVE on-board software*, Apache-2.0.
- [SUCHAI] University of Chile, *SUCHAI Flight Software*, GPL-3.0.
- [SAVOIR] ESA, *SAVOIR documents* page (functional interfaces for AOCS sensors and actuators).
- [PYCUBED], [PROVES], [ACUBESAT-OBC], [ORESAT-C3] open on-board computer projects, repositories read 15 December 2026.
- [C2A-AOBC] Intelligent Space Systems Laboratory, University of Tokyo, *c2a-aobc* attitude-control module, MIT licence.
- [GC-SURVEY] GenCube project, research note 09, *Unit command and telemetry protocols*, 15 December 2026.
- [GENCUBE] GenCube, open CubeSat product-line tool by the author (MIT licence), protocol record format `gencube.protocol/1`.
- From this series: O1, *Spacecraft Mission Operations*, Ch. 3 and NUMBER_LOG; S2, S3, S4 for the survivability questions of S7-DR-04. S6, *On-board Computers and FPGAs*, Ch. 6 §6.2.3 for the CAN higher layer and why EOSAT-1's baseline has none.

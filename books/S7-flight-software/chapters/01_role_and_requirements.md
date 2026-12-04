# Chapter 1 — Flight Software in the Spacecraft

> **Recommended background.** ECSS-E-ST-40C Rev.1 (*Software*) and ECSS-E-ST-70-41C (*Telemetry and telecommand packet utilization*), both free after registration at ecss.nl; Chapter 8 of NASA's *State-of-the-Art Small Spacecraft Technology* (2026). From this series, D1, *Concurrent Spacecraft Design*, Chapter 12 (on-board data handling) and O1, *Spacecraft Mission Operations*, Chapter 3 (packets and services). This chapter sets up the vocabulary and the EOSAT-1 baseline that every later chapter uses.

Every function a spacecraft performs without a person in the loop runs through its on-board software (OBSW) or through logic placed beside it in a field-programmable gate array (FPGA). The OBSW decodes and checks each telecommand, samples and packs the housekeeping, keeps on-board time, runs the attitude control law, decides when a voltage is low enough to shed load, and records what happened while the spacecraft was out of contact. On a small mission it is also the part of the spacecraft most likely to be changed after launch. This chapter describes what flight software does and how its functions are divided between processor, programmable logic and ground; where its requirements come from and how to write them so that they can be verified; what EOSAT-1's on-board software looks like when read from its configuration; and how to estimate, at concept level, the processing, memory and data-rate budgets that bound the design. Two design-review findings come out of the budgets, and the chapter closes with a map of how the rest of the book uses the open simulator.

## Learning outcomes

By the end of this chapter, you will be able to:

1. List the functions of a spacecraft's on-board software and allocate each to processor software, FPGA logic or the ground, with reasons.
2. Derive on-board software requirements from mission, operations and subsystem needs, and give each a verification method.
3. Describe EOSAT-1's on-board software architecture (boot loader, application, services, FPGA functions) from its configuration files.
4. Estimate the processing, memory and telemetry budgets of an on-board software at concept level and state their margins.

---

## 1.1 What flight software does

### 1.1.1 Functions

ECSS-E-ST-40C Rev.1 treats flight software as a product with its own requirements, design, verification and maintenance [ECSS-E-40], and ECSS-E-ST-70-41C defines a set of standard services through which the ground sees most of what that product does [ECSS-PUS]. Grouping the services by purpose gives seven functions that almost every on-board software performs.

**Commanding.** Telecommands arrive as transfer frames, are reassembled into space packets, checked for length, checksum, application process identifier (APID), service type and arguments, and then executed. Each step reports success or failure to the ground through the request verification service (service 1, S1). On EOSAT-1 the ground can reach 220 telecommands across 14 services, of which 120 are service 8 functions that act on a subsystem (§1.3.3).

**Telemetry.** Housekeeping parameters are sampled at fixed intervals, scaled, packed into packets defined by structure identifiers (SIDs) and released to the downlink or to a packet store (S3). Events report discrete occurrences with a severity (S5).

**Time.** The OBSW keeps a counter of seconds and fractions from an agreed epoch, time-stamps every telemetry packet, accepts corrections from the ground (S9) and fires commands at an absolute time (S11). Chapter 7 treats this function in full.

**Autonomy.** On-board monitoring (S12) compares parameters against limits; event-action (S19) links events to commands; on-board control procedures (OBCPs, S18) execute short scripted sequences. ECSS-E-ST-70-11C defines graded levels of on-board autonomy for mission execution, from real-time ground control through time-tagged commands and event-driven on-board procedures to goal-oriented operation [ECSS-E-70-11]. EOSAT-1 uses the first three.

**Fault detection, isolation and recovery (FDIR).** A subset of the monitoring and event-action rules exists to protect the spacecraft: shedding load on low battery, switching to a redundant unit, entering safe mode. The OBSW also services the watchdog, whose expiry resets the processor if the software stops running.

**Data management.** Packet stores hold telemetry for later dump (S15); large transfers move blocks of data (S13); the memory management service loads, dumps and checks memory (S6).

**Maintenance.** New code and new tables are uploaded through S6 or as files, checked, and activated without losing the spacecraft. Parameter management (S20) changes individual values.

Those seven functions, and the services that carry them, are the subject of Parts III and IV of this book. The ground sees only the services; the remaining work of the OBSW (task scheduling, drivers, the data pool, redundancy management) is invisible to operators but takes most of the processor time.

### 1.1.2 Processor, FPGA or ground: an allocation method

A function can be implemented in three places. Software on the processor can be changed in flight, handles complex logic cheaply and is the default. Logic in an FPGA processes every bit at line rate with fixed latency, keeps running when the processor hangs, and is harder to change and to verify. The ground has unlimited processing and a human, but sees the spacecraft only during passes and with a delay.

The following criteria, applied in order, settle most allocations.

1. **Bit-level throughput.** A function that must touch every bit or symbol of a data stream at line rate (channel coding, randomisation, frame synchronisation, high-rate compression) belongs in logic. A processor at 80 MHz can do it at kilobit rates, but at the cost of load that grows with the rung of the rate ladder and of timing that varies with interrupts.
2. **Latency and determinism.** A function with a hard deadline shorter than the processor's scheduling jitter (a few milliseconds on an RTOS, Chapter 3) belongs in logic. Control loops at a few hertz fit in software.
3. **Independence.** A function whose job is to recover from a processor failure (the last-resort watchdog, the reconfiguration that switches to the redundant computer) must not depend on that processor. Logic, or a separate small controller, provides that independence.
4. **Context and judgement within a pass gap.** A decision that needs the state of several subsystems and must be taken before the next contact (load shedding, safe-mode entry) belongs in processor software. EOSAT-1's median gap between contacts is 33.3 min and the maximum 79.3 min (O1 NUMBER_LOG), which sets how long a fault can wait for the ground.
5. **Changeability.** A function likely to change after launch (an FDIR threshold, a payload sequence, a control gain) belongs in software, and preferably in a table or a procedure rather than in code.
6. **Everything else** goes to the ground, where it is cheapest to build, verify and change: planning, orbit determination, long-term trending.

SOA-2026 notes that FPGAs on small spacecraft are commonly used for bus and interface functions beside a processor, and surveys the radiation-tolerant devices available [SOA-2026]. EOSAT-1's configuration models the link layers (transfer frames, Reed–Solomon coding, the communications link transmission unit (CLTU) with its BCH code) in the simulator's radio package but names no device that performs them on board. This volume places them in a companion FPGA on each OBC board [EXTENSION E-1], together with an independent watchdog and the reconfiguration logic that switches between OBC-A and OBC-B.

### 1.1.3 The cost of software on a small mission

On a CubeSat the hardware is bought and the software is written. A team of five may spend more effort on the OBSW and its tests than on any other subsystem, and the effort shows little sign of falling with spacecraft size: a 6U spacecraft needs the same telecommand path, the same safe-mode chain and the same image-update mechanism as a large one. NASA classifies CubeSat and SmallSat mission software as Class C, the class for mission support and secondary objectives, with a reduced requirement set compared to the Class B software of primary-objective missions [NPR-7150]. ECSS reaches a similar outcome by tailoring the processes of ECSS-E-ST-40C Rev.1 to the software's criticality category [ECSS-E-40]. Chapter 2 develops both.

The open simulator gives a measure of the verification effort behind even a modelled OBSW: its repository holds 358 test files, from unit tests of packet encoding to acceptance tests that fly whole procedures (NUMBERS.md inventory). Most of those tests exist because a defect was found by an operator running the real system. The lesson of the simulator's own history, recorded in comments throughout `sim/configs/eosat1/`, is that the expensive defects are interface defects: a function routed to the wrong number, a parameter declared in one file and missing from another, a region declared read-only in one place and writable in another. Chapter 6 returns to the database as the defence against them.

---

## 1.2 Where on-board software requirements come from

### 1.2.1 Mission and operations

The first source of OBSW requirements is the operations concept. ECSS-E-ST-70-11C Rev.1 (*Space segment operability*) is the standard that turns operations needs into requirements on the space segment, and a large share of its clauses fall on the software [ECSS-E-70-11]. They cover observability (every commanded action produces telemetry that confirms it), commandability (every function the ground needs can be reached by telecommand, and the critical ones are protected against inadvertent execution), on-board time (time is monotonic and correlated to the ground), the levels of autonomy for mission execution, data management and failure management, and the provisions for software maintenance in flight.

For EOSAT-1, the operations concept in O1 adds mission-specific needs. The spacecraft must remain commandable through a boot-loader path that does not depend on the application image; its telemetry must fit a three-rung rate ladder (SAFE 1 kbit/s, LOW 16 kbit/s, HIGH 128 kbit/s, `subsystems/ttc.yaml`); and the 30 min separation timer (`simulation.yaml` `phases.separation_timer_s = 1800`) defines when the on-board computer first starts.

### 1.2.2 Subsystems as clients

The second source is the other subsystems, each of which uses the OBSW as a service provider.

- **AOCS** needs a control task at its integration rate (0.5 s, `aocs.yaml` `integration.h_s`), sensor data within a bounded age, actuator commands within a bounded latency, mode management and patchable gains (`memory_map.yaml` `aocs_gains`).
- **EPS** needs fast monitoring of bus voltage and state of charge, and a load-shed sequence that runs in a known time.
- **TCS** needs slow control loops for the heaters, and limits on the OBC's own temperature.
- **TT&C** needs the packet and frame layers, rung switching and the transmitter and antenna commands that work from the boot loader.
- **Payload** needs imaging sequences, large data handling and a store for its products.

Each of these becomes a set of derived requirements on rate, latency, memory and failure behaviour. The volumes that own each subsystem state the needs (S3 for the power chain, S4 for attitude control, S2 for thermal control); this volume states how the software meets them.

### 1.2.3 Writing verifiable software requirements

A software requirement is verifiable when a test, analysis, review of design or inspection can show, with a pass or fail outcome, that the software meets it. ECSS-E-ST-40C Rev.1 assigns each requirement in the software requirements specification a verification method and traces it to the system requirements above it [ECSS-E-40]. A requirement becomes verifiable when it states the trigger and the observable response, gives the number and its tolerance, names the configuration state in which it applies, and says one thing only. Table 1.1 applies these rules to six EOSAT-1 requirements.

**Table 1.1** — Six EOSAT-1 OBSW requirements written for verification. Values from the configuration files named; method T test, A analysis, R review of design, I inspection.

| ID | Requirement | Source of the value | Method |
|---|---|---|---|
| OBSW-TC-010 | While `sw_image` = 0, the OBSW shall reject at acceptance every telecommand outside the boot-loader set and report TM[1,2] with failure code 0x0006. | `manual/04_obdh.md` §3.2 | T |
| OBSW-TC-020 | The OBSW shall increment `tc_recv_count` (0x0304) for every received telecommand and `tc_exec_count` (0x0305) or `tc_reject_count` (0x0306) for each outcome, so that the first equals the sum of the other two at every sample. | `manual/04_obdh.md` §4.1 | T |
| OBSW-HK-010 | After `OBC_BOOT_APP` completes, the OBSW shall generate SIDs 1 and 11 only, until the ground enables other SIDs with TC[3,5]. | `simulation.yaml` `default_enabled_sids` | T |
| OBSW-WD-010 | The OBSW shall service the hardware watchdog at least once every 30 s in every application mode in which the watchdog is armed. | `obdh.yaml` `watchdog_period_ticks` | A, T |
| OBSW-MEM-010 | The OBSW shall reject a TC[6,2] memory load to a region declared `ro` with failure code 0x0002, and to an undeclared address with 0x0001. | `memory_map.yaml` header | T |
| OBSW-CPU-010 | Worst-case processor utilisation in each OBC mode shall not exceed 50 % at PDR. | E-9 margin policy | A |

*[Source: ECSS-E-ST-40C Rev.1 software requirements and verification processes; EOSAT-1 configuration files as named]*

The last requirement shows a common trap. "Worst-case utilisation" must be defined (measured how, over what window, in which mode), or the analysis and the test will measure different things. Chapter 3 defines it as the sum over periodic tasks of worst-case execution time divided by period, plus a measured background share, and Chapter 15 shows how to measure it on a target.

---

## 1.3 The EOSAT-1 on-board software

### 1.3.1 OBC hardware as the software sees it

EOSAT-1 carries two identical on-board computers in cold redundancy, OBC-A active and OBC-B off. Each has a fault-tolerant LEON3 processor at 80 MHz running RTEMS, 256 MB of EDAC-protected RAM, 2 GB of EDAC-protected flash and an interface to both CAN buses; both units draw from the unswitchable `obc` line of the power distribution module, so an OBC is always powered after separation (`manual/04_obdh.md` §2.1). The manual names no part. This volume takes a GR712RC-class dual-core LEON3FT device from Frontgrade Gaisler, of which the OBSW uses one core [EXTENSION E-2], as the EOSAT-1 series baseline also records [GAISLER]. RTEMS provides the kernel, and its documentation set covers the classic API, the rate-monotonic manager used in Chapter 3 and the board support packages for LEON processors [RTEMS-DOC]. Figure 1.1 shows the OBC in its context.

The address space the software sees is declared in one file, `memory/memory_map.yaml`, which the simulator's memory service and the ground's memory browser both read. Table 1.2 lists the regions with the interpretation this volume gives them.

**Table 1.2** — EOSAT-1 memory regions (`memory/memory_map.yaml`) and their interpretation [EXTENSION E-2].

| Region | Start | Size | Access | Interpretation |
|---|---|---|---|---|
| `boot_rom` | 0x00000000 | 64 KiB | read-only | boot loader in PROM, mask-programmed |
| `boot_backup` | 0x00010000 | 64 KiB | read-only | second copy of the boot loader |
| `app_a` | 0x00100000 | 512 KiB | read-write | application image A (active) in flash |
| `app_b` | 0x00180000 | 512 KiB | read-write | application image B (upload target) in flash |
| `config` | 0x00200000 | 128 KiB | read-write | parameter and table store in flash |
| `scratch_ram` | 0x20000000 | 256 KiB | read-write | RAM window open to S6 load and dump |
| `aocs_gains` | 0x20100000 | 12 octets | read-write | three float32 torque gains bound to the live AOCS model |

*[Source: `sim/configs/eosat1/memory/memory_map.yaml`]*

Later chapters return to this map often. A write anywhere not declared is rejected with failure code 0x0001, and a write to a read-only region with 0x0002, so the map is the single statement of what the ground may patch. And the `aocs_gains` region is bound to live state: a patch changes the spacecraft's behaviour at the next control cycle. Chapter 10 uses it to show why such regions need read-back verification.

### 1.3.2 Boot loader and application: two programs, two APIDs

EOSAT-1's OBC runs one of two programs at a time. The boot loader is a minimal environment in PROM; the application is the full OBSW loaded from flash. The parameter `sw_image` (0x0311) says which is running (0 boot loader, 1 application), and `boot_state` (0x0A15) says how far a boot has progressed: 0 idle in the boot loader, 1 verifying the image checksum, 2 application running, 3 last boot failed (`manual/04_obdh.md` §3).

The two programs use different APIDs, 2 for the boot loader and 1 for the application (`mission.yaml` `bootloader_apid`, `spacecraft_apid`). The separation lets the ground tell from the first octets of a packet which program produced it, without decoding the contents, and keeps the boot loader's telemetry definitions independent of the application's database. The boot loader emits only the beacon structure, SID 11, and accepts only a restricted command set: boot, reboot, unit and bus selection, boot inhibit, reboot-counter reset, diagnostics, a beacon request, the connection test, parameter get and set, the first-contact power, transmitter and antenna commands, and the mission-phase declaration. Every other command is rejected at acceptance with failure code 0x0006 (`manual/04_obdh.md` §3.2). The application then provides the full set of 15 services. Figure 1.2 shows the two programs and the layers of the application.

![Figure 1.1](figures/out/fig_s7_01_1_context.png)

**Figure 1.1** — Context of EOSAT-1's on-board software. The companion FPGA [EXTENSION E-1] handles the coded bit streams to and from the S-band radio and holds the independent watchdog; the processor runs the boot loader or the application; subsystems are reached over the dual CAN bus. The payload's 20 000 MB image memory is a separate memory from the OBC's 2 GB flash.

*[Source: `manual/04_obdh.md` §2–3; `subsystems/ttc.yaml`; `subsystems/payload.yaml`; figures/scripts/fig_s7_01_1_context.py]*

![Figure 1.2](figures/out/fig_s7_01_2_layers.png)

**Figure 1.2** — Software layers of the EOSAT-1 OBC. The boot loader (left) is a separate program in PROM with its own APID and command set. The application image (right) holds the mission applications, the PUS services, a middleware layer and the RTEMS kernel with board support.

*[Source: `manual/04_obdh.md` §3; `mcs/pus_services.yaml`; `memory/memory_map.yaml`; figures/scripts/fig_s7_01_2_layers.py]*

### 1.3.3 Services, functions and parameters

The application's interface to the ground is defined by four catalogues in the configuration: the telecommand catalogue (`commands/tc_catalog.yaml`), the parameter list (`telemetry/parameters.yaml`, 458 parameters), the event catalogue (`events/event_catalog.yaml`, 155 event types) and the service configuration (`mcs/pus_services.yaml`, 15 services). The monitoring files add 41 S12 definitions and 30 S19 rules (NUMBERS.md inventory).

**Table 1.3** — EOSAT-1 telecommands by PUS service, and service 8 functions by owning subsystem.

| Service | Purpose | TCs | | Subsystem (S8 functions) | Functions |
|---|---|---|---|---|---|
| S1 | request verification (reports only) | 0 | | AOCS (incl. star trackers, wheels, magnetorquers) | 24 |
| S2 | device access | 49 | | Payload (incl. focal-plane cooler) | 20 |
| S3 | housekeeping | 4 | | TT&C | 20 |
| S5 | event reporting | 2 | | EPS | 17 |
| S6 | memory management | 8 | | OBC (incl. mission phase) | 15 |
| S8 | function management | 120 | | TCS (incl. heaters) | 13 |
| S9 | time management | 2 | | Propulsion | 11 |
| S11 | time-based scheduling | 6 | | **Total** | **120** |
| S12 | on-board monitoring | 7 | | | |
| S13 | large data transfer | 4 | | | |
| S15 | on-board storage | 5 | | | |
| S17 | test | 1 | | | |
| S18 | OBCP management | 5 | | | |
| S19 | event-action | 5 | | | |
| S20 | parameter management | 2 | | | |
| **Total** | | **220** | | | |

*[Source: analysis/ch01_budgets.py (WE1_1), reading `commands/tc_catalog.yaml` and `mcs/pus_services.yaml`]*

Service 8 dominates. On EOSAT-1, as on many small spacecraft, function management is the general-purpose way of reaching a subsystem: each function is a number with an argument schema, and the OBSW routes it to the subsystem software that owns it. The simulator's history shows the risk in this design. Several event-action rules once dispatched a function number that belonged to a different subsystem from the one their description named, and one of them booted the OBC application out of the boot loader at start-up; the corrected rules carry the history in comments (`monitoring/s19_rules.yaml`, ea 4003). Function numbers are an interface, and an interface needs a single declaration that both the ground and the OBSW are generated from (Chapter 6).

> **Worked example 1.1. Allocating EOSAT-1's on-board functions**
>
> *Inputs.* The functions of §1.1.1; the service and function counts of Table 1.3 (`tc_catalog.yaml`, `pus_services.yaml`); the link functions modelled in `sim/packages/smo-rfsim/…/ccsds/`; extension E-1; the allocation criteria of §1.1.2.
>
> *Method.* Take each function and apply the criteria in order: bit-level throughput, latency, independence, context within a pass gap, changeability. Record the owner and the deciding criterion. Then check that every one of the 15 configured services has exactly one on-board owner.
>
> *Result.* Table 1.4.
>
> **Table 1.4** — Allocation of EOSAT-1's on-board functions.
>
> | Function | Owner | Deciding criterion |
> |---|---|---|
> | CLTU start-sequence search, BCH(63,56) decoding, TC frame extraction | FPGA | bit-level throughput; works when the processor is in the boot loader |
> | TM frame build, ASM, randomiser, RS(255,223) encoding | FPGA | bit-level throughput at up to 128 kbit/s |
> | Last-resort watchdog, OBC-A/B reconfiguration | FPGA | independence from the processor it supervises |
> | TC acceptance, S1 reports (all 15 services) | processor | context: APID, service, arguments, mode |
> | S3 housekeeping, S5 events | processor | changeability (structures, intervals) |
> | S12 monitoring, S19 event-action, S18 OBCPs | processor | context within a pass gap; thresholds change in flight |
> | AOCS control law (2 Hz) | processor | latency of 0.5 s fits software; gains are patched (S6) |
> | Time keeping, S9, S11 | processor (counter in hardware) | changeability; time stamps needed by every service |
> | S6 memory load, dump, check; S13; S15 | processor | context; region protection |
> | Contact planning, orbit determination, trending | ground | no on-board deadline |
>
> *Check.* The script lists 15 configured services, of which 14 carry telecommands and one (S1) carries only reports; no telecommand service is missing from the configuration, so each service has exactly one on-board owner, the processor. The FPGA functions sit below the packet layer and own no PUS service. The check passes.
>
> *Sanity check.* The split matches the conventional one for small spacecraft: frame and coding layers in logic, services in software [SOA-2026].

*[Source: analysis/ch01_budgets.py (WE1_1); extension E-1]*

### 1.3.4 What the FPGA does

The companion FPGA of extension E-1 performs four functions. On the uplink, it searches for the CLTU start sequence, decodes the BCH(63,56) codeblocks of CCSDS 231.0-B-4 (each 8-octet codeblock carries 7 information octets) and passes complete TC transfer frames to the processor [CCSDS-231]. On the downlink, it builds TM transfer frames of 1115 octets per virtual channel, prefixes the attached sync marker, randomises and applies RS(255,223) coding per CCSDS 131.0-B-5 [CCSDS-131, CCSDS-132]. It holds the independent watchdog, set longer than the software watchdog so that the two never race [EXTENSION E-5]. And it checks the CRC of the boot path.

These choices put two hard interfaces into the software design. The register interface between processor and FPGA defines how frames cross from logic to software (Chapter 12), and the division of the link layers defines which counters, such as the frame error count and the frame acceptance report of COP-1, the software reads from the FPGA rather than computing itself (Chapter 5).

---

## 1.4 First budgets

At concept level the OBSW has three budgets: processor time, volatile memory and non-volatile memory, plus the telemetry it generates, which loads the downlink. Each is estimated from the configuration where it gives a value and from labelled assumptions where it does not, then compared with a margin policy. The configuration gives no policy, so this volume assumes one: at least 50 % margin at PDR, 25 % at CDR and 10 % at launch, measured as worst-case use against capacity [EXTENSION E-9]. These steps resemble the staged power margins of ECSS practice for hardware, and they will be replaced if the author adopts a cited policy.

### 1.4.1 Processor and memory budget

The processor's nominal load is configured as 35 % (`obdh.yaml` `cpu_baseline_pct`), and the OBDH model adds a mode offset (SAFE −10 points, EMERGENCY +20 points) and Gaussian noise of 2 points (`obdh_basic.py`). The ground's limits on `cpu_load` (0x0302) are 85 % yellow and 98 % red (`manual/04_obdh.md` §7).

Volatile memory has no configured budget at all. The method is to list every RAM consumer the configuration implies, size the ones it fixes, assume the others and state which is which.

> **Worked example 1.2. EOSAT-1 OBSW resource budget at PDR**
>
> *Inputs.* `obdh.yaml` `cpu_baseline_pct = 35.0`; mode offsets and noise from `obdh_basic.py`; RAM 256 MB and flash 2 GB (`manual/04_obdh.md` §2.1, taken as 256 MiB and 2 GiB); region sizes from `memory_map.yaml`; capacities from `mcs/pus_services.yaml` (S11 256 commands, S18 16 × 32 steps, S19 32 rules, S12 64 definitions, S5 500 log entries, S15 store sizes); the maximum TC packet of 1017 octets (1024-octet TC frame less the 5-octet header and 2-octet frame error control field [CCSDS-232]); margin policy E-9.
>
> *Method, processor.* Utilisation per mode is the baseline plus the mode offset; the worst case adds three standard deviations of the model noise; margin is 100 % minus the worst case.
>
> *Method, RAM.* Sum the consumers. Stored commands (S11, S18, S19) are sized for the largest TC packet plus 8 octets of tag, which is the worst case. Kernel, stacks, record sizes and buffers are assumptions.
>
> *Result, processor.* Table 1.5.
>
> **Table 1.5** — Processor utilisation and margin by OBC mode against the E-9 policy.
>
> | Mode | Load (%) | Load + 3σ (%) | Margin at + 3σ (%) | PDR ≥ 50 | CDR ≥ 25 | Launch ≥ 10 |
> |---|---|---|---|---|---|---|
> | NOMINAL | 35 | 41 | 59 | met | met | met |
> | SAFE | 25 | 31 | 69 | met | met | met |
> | EMERGENCY | 55 | 61 | 39 | **not met** | met | met |
>
> *Result, RAM.* Table 1.6.
>
> **Table 1.6** — RAM budget of the EOSAT-1 application. C calculated from configuration, A assumption.
>
> | Consumer | Octets | Label |
> |---|---|---|
> | Application image copy (code and data) | 524 288 | C |
> | RTEMS kernel, workspace and C library heap | 2 097 152 | A |
> | Task stacks, 12 tasks × 32 KiB | 393 216 | A |
> | S11 schedule, 256 slots × 1025 octets | 262 400 | C |
> | S18 OBCPs, 16 × 32 steps × 1025 octets | 524 800 | C |
> | S19 rules, 32 × 1025 octets | 32 800 | C |
> | S12 definitions, 64 × 64 octets | 4 096 | A |
> | S5 event log, 500 × 64 octets | 32 000 | A |
> | Parameter pool, 458 × 16 octets | 7 328 | A |
> | TM frame queue, 64 × 1115 octets | 71 360 | A |
> | TC input buffers, 16 × 1024 octets | 16 384 | A |
> | Scratch RAM window open to S6 | 262 144 | C |
> | **Total** | **4 227 968 (4.03 MiB)** | |
>
> The total is 1.58 % of 256 MiB, a margin of 98.42 %. Assumed items make up 62.0 % of the total, so the conclusion rests mainly on assumptions; but the kernel allowance would have to grow by a factor of 63.0 before the 50 % PDR margin were used up.
>
> *Check.* Processor: the NOMINAL margin to the yellow limit is 85 − 35 = 50 percentage points (NUMBERS H5b), consistent with the table. RAM: the three stored-command tables, which are calculated, sum to 820 000 octets; with every assumed item doubled the total is 2.55 % of RAM.
>
> *Sanity check.* RTEMS-class OBSWs on small spacecraft fit in a few megabytes; a 256 MB RAM is generous for this software and was presumably sized for payload buffering or for scrubbing headroom. The processor, by contrast, is loaded to a third, which is a normal concept-stage figure.

*[Source: analysis/ch01_budgets.py (WE1_2_cpu, WE1_2_ram); extension E-9]*

The processor result exposes a finding. EOSAT-1's EMERGENCY mode adds 20 points of load, the opposite of what a contingency mode usually does; the model's comment gives no reason. With the 3σ noise the worst case is 61 %, which leaves 39 % margin and fails the assumed PDR step of 50 %.

> **Design-review finding S7-DR-02. EMERGENCY-mode processor load fails the assumed PDR margin.**
>
> *Observation.* `obdh_basic.py` adds +20 points to the 35 % baseline in EMERGENCY mode; with the model's 2-point noise at 3σ the worst case is 61 % and the margin 39 %, below the 50 % PDR step of extension E-9. NOMINAL (59 %) and SAFE (69 %) meet it.
>
> *Options.* (a) Accept: E-9 is an assumption, and the CDR and launch steps are met; record a waiver at PDR. (b) Identify what EMERGENCY runs that NOMINAL does not (diagnostic dumps, extra monitoring) and schedule it in the background task so that it yields to the rate groups. (c) Lower the baseline: the EMERGENCY case meets the PDR step if the NOMINAL baseline is at most 24 % (Problem 1.6). (d) Treat the +20 as a training device in the simulator and state a flight value separately.
>
> *Recommendation.* Option (b), with (a) as the PDR disposition. The analysis in Chapter 3 shows the periodic task set is schedulable at much higher load, so the risk is erosion of margin; no deadline is at stake.

### 1.4.2 Telemetry generation budget

Housekeeping generation is set by the 11 structures in `telemetry/hk_structures.yaml`. Each packet carries a 6-octet primary header [CCSDS-133], a 9-octet PUS secondary header as tailored for EOSAT-1 (version, service and subtype in 3 octets, then a 6-octet CUC time), a 2-octet SID, the parameter octets and a 2-octet packet error control field. For structure $i$ with packet length $L_i$ octets and collection interval $T_i$, the generation rate is

$$R_{HK} = \sum_{i} \frac{8 L_i}{T_i}$$

and the channel rate after framing and Reed–Solomon coding, for 1115-octet frames with a 1107-octet data field and RS(255,223), is

$$R_{ch} = R_{HK} \cdot \frac{1115}{1107} \cdot \frac{255}{223}$$

The duty of a rung of rate $R_{rung}$ is $R_{ch}/R_{rung}$; above 100 % the backlog grows and, as O1 Chapter 3 describes, the oldest packets are dropped. The frame overhead assumes no operational control field in the frame trailer; Chapter 5 repeats the calculation with the CLCW present.

> **Worked example 1.3. EOSAT-1 housekeeping generation budget**
>
> *Inputs.* Packet lengths and intervals of the 11 SIDs (`hk_structures.yaml`, via `analysis/00_baseline_check.json`); boot set SIDs 1 and 11 (`simulation.yaml` `default_enabled_sids`); frame length 1115 octets with 1107-octet data field (`rfsim.yaml`, `ttc.yaml`); RS(255,223) [CCSDS-131]; rungs 1, 16 and 128 kbit/s (`ttc.yaml`).
>
> *Method.* Apply the two equations above to all SIDs and to the boot set.
>
> *Result.* All 11 SIDs generate 1755.4 bit/s, which needs 2021.8 bit/s of channel (overhead factor 1.1518). That is 12.64 % of the LOW rung, 1.58 % of HIGH and 202.2 % of SAFE. The boot set generates 847.7 bit/s, 976.4 bit/s of channel, 97.6 % of SAFE. SID 1 (EPS, 105 octets every second) is 47.9 % of the total on its own (Figure 1.3).
>
> *Check.* Second route: the sum of packet octets times eight divided by intervals, recomputed independently in the chapter script, gives 1755.4 bit/s; the baseline script also packed every structure with the simulator's own `TMBuilder` and counted the emitted octets, with the same result (NUMBERS H1a). Ratio check: HIGH duty is LOW duty divided by 8, the rung ratio.
>
> *Sanity check.* A full housekeeping set of under 2 kbit/s is typical for a 6U spacecraft; LOW was chosen as the routine rung for that reason (`ttc.yaml` comment).

*[Source: analysis/ch01_budgets.py (WE1_3_hk); analysis/00_baseline_check.py]*

![Figure 1.3](figures/out/fig_s7_01_3_hk_per_sid.png)

**Figure 1.3** — Housekeeping generation per SID for EOSAT-1, all 11 structures enabled (1755.4 bit/s). The orange bars are the two SIDs enabled when the application boots; together they fill 97.6 % of the SAFE rung once framed and coded.

*[Source: analysis/00_baseline_check.json `per_sid`; figures/scripts/fig_s7_01_3_hk_per_sid.py]*

The boot-set result is a design point the volume returns to in Chapter 5: the application's default telemetry fits the 1 kbit/s rung with 2.4 % to spare, so the ground can add only the TCS structure (6.7 bit/s) before SAFE overflows (Problem 1.4). The budget also exposes a documentation finding. The OBDH manual gives a table of telemetry by mode that matches neither the configured structures nor the boot-loader beacon.

> **Design-review finding S7-DR-01. The OBDH manual's telemetry table disagrees with the configured structures.**
>
> *Observation.* `manual/04_obdh.md` §5 gives NOMINAL 256-octet packets at 1 Hz (2048 bit/s), SAFE 128 octets at 0.1 Hz (102.4 bit/s) and boot loader 64 octets at 0.01 Hz (5.12 bit/s); §3.5 repeats the 0.1 Hz SAFE rate. The configuration generates 1755.4 bit/s from 11 structures of 29 to 153 octets at intervals of 1 to 60 s, the manual's NOMINAL figure being 16.7 % higher, and the boot-loader beacon is SID 11, 29 octets every 30 s (7.73 bit/s). Comments in `simulation.yaml` and `ttc.yaml` give a third value, 1378.5 bit/s (NUMBERS H1a). No configured mechanism lowers the HK rate on entry to SAFE.
>
> *Options.* (a) Correct the manual to the configuration, which is authoritative (drafting brief §2). (b) Implement the SAFE-mode rate reduction the manual describes, as a mode-dependent HK enable set, and recompute the SAFE-rung duty. (c) Leave both and document the mismatch for training.
>
> *Recommendation.* (a) now and (b) as a design study in Chapter 6: a SAFE-mode HK set is a real design need, because the full set overflows the SAFE rung by a factor of two.

### 1.4.3 Non-volatile memory budget

The OBC flash holds the two application images, the configuration store and the packet stores. The boot loader lives in its own PROM (two copies of 64 KiB). The payload's 20 000 MB image memory (`payload.yaml`) is a separate memory and does not appear in this budget [EXTENSION E-2]. Table 1.7 sums the contents.

**Table 1.7** — Non-volatile memory budget of the EOSAT-1 OBC flash.

| Item | Octets | Source |
|---|---|---|
| Application image A | 524 288 | `memory_map.yaml` `app_a` |
| Application image B | 524 288 | `memory_map.yaml` `app_b` |
| Configuration store | 131 072 | `memory_map.yaml` `config` |
| S15 HK store | 4 194 304 | `pus_services.yaml` s15 |
| S15 event store | 524 288 | `pus_services.yaml` s15 |
| S15 science store | 8 388 608 | `pus_services.yaml` s15 |
| S15 alarm store | 262 144 | `pus_services.yaml` s15 |
| **Total** | **14 548 992 (13.88 MiB)** | 0.677 % of 2 GiB |

*[Source: analysis/ch01_budgets.py (WE1_2_nv)]*

If the manual's "2 GB" is read as 2 × 10⁹ octets the share is 0.727 %; either way the flash is nearly empty. Flash capacity will not constrain this OBSW. What does constrain it is the image size: at 512 KiB per region the application must fit 512 KiB including its checksum, and the time to upload a full image through 512-octet memory loads is 1282 s of back-to-back uplink, 2.25 passes of the 570 s longest pass found with the simulator's propagator (Chapter 11; the 514 s quoted in a `ttc.yaml` comment would give 2.49). An application that outgrows its region forces a change to the memory map, the boot loader and the ground database at once.

---

## 1.5 How this book is organised around the simulator

The simulator in `sim/` stands in for the flight software throughout the book. Its service dispatcher is the executable model of telecommand acceptance and S1 reporting; its OBDH model implements the boot loader, watchdog, clock and memory scrub; its monitoring loader runs S12 and S19; its OBCP engine runs the four configured procedures; its radio package implements the frame and coding layers that the FPGA designs of Chapters 12 and 13 are verified against. Each chapter reads one of these modules, measures it, and in places finds that it differs from the manual or from flight practice. Those differences are recorded as design-review findings with an identifier of the form S7-DR-nn and are not fixed in the text: finding and arguing a discrepancy is part of the engineering this book teaches.

Part I continues with the process that makes software trustworthy (Chapter 2) and the real-time theory that makes it timely (Chapter 3). Part II places the OBSW on an operating system and framework and follows bytes across the space link (Chapters 4 and 5). Part III takes the services one at a time (Chapters 6 to 11). Part IV moves the link functions into the FPGA (Chapters 12 and 13), and Part V shows by analysis and test that the result meets its requirements and stays safe (Chapters 14 to 16).

---

## Summary

On-board software performs commanding, telemetry, time, autonomy, FDIR, data management and maintenance, and the PUS services of ECSS-E-ST-70-41C expose most of it to the ground. Functions are allocated to FPGA logic when they work on every bit at line rate, need latency below the scheduler's jitter or must survive a processor failure; to processor software when they need context, must act within a pass gap or will change in flight; and to the ground otherwise. Requirements come from the operations concept (ECSS-E-ST-70-11C) and from the subsystems that use the OBSW as a service provider, and each needs a trigger, a number, a configuration state and a verification method.

EOSAT-1's OBSW runs on cold-redundant LEON3FT computers under RTEMS as two programs: a boot loader with APID 2, a beacon and a restricted command set, and an application with APID 1 and 15 services carrying 220 telecommands, 120 of them service 8 functions. A companion FPGA [EXTENSION E-1] holds the link coding and the independent watchdog. At concept level the processor is loaded to 35 % nominal, RAM use is about 4 MiB of 256 MiB and flash use about 14 MiB of 2 GiB; full housekeeping generates 1755.4 bit/s, 12.64 % of the LOW rung, and the boot set fills 97.6 % of the SAFE rung. Two findings were raised: the EMERGENCY-mode load fails the assumed PDR margin (S7-DR-02) and the OBDH manual's telemetry table matches neither the configuration nor its comments (S7-DR-01).

---

## Problems

**1.1** Allocate each function to processor software, FPGA logic or the ground, and give the deciding criterion of §1.1.2: (a) a JPEG-like compressor for 20 MB images produced at one image per pass; (b) the centroiding loop of a star tracker at 10 Hz; (c) an S12 limit check on battery temperature.

**1.2** Rewrite as verifiable requirements, each with a verification method: (a) "The OBSW shall respond quickly to telecommands." (b) "Telemetry shall be complete." (c) "The software shall be robust to memory errors." (d) "Safe mode shall always work." (e) "The boot loader shall be small."

**1.3** The AOCS structure SID 2 is sent every 1 s instead of every 4 s. Compute the new housekeeping generation rate, the channel rate and the duty of the LOW rung.

**1.4** With SIDs 1 and 11 enabled at boot, which other SIDs can be added while the framed and coded telemetry still fits the SAFE rung? What duty results?

**1.5** Size the non-volatile memory needed for the two application images, the configuration store and the four S15 stores of EOSAT-1, and express it as a percentage of a 2 GiB flash.

**1.6** For EMERGENCY mode to meet the 50 % PDR margin of extension E-9 at the model's +3σ load, what is the largest NOMINAL baseline load the processor may have?

**1.7** The S11, S18 and S19 tables of Table 1.6 are sized for 1025-octet slots. If each slot instead held a 64-octet telecommand plus 8 octets of tag, how many octets would be saved, and what share of the RAM total of Table 1.6 is that? What does the design lose?

**1.8** Explain, with reference to the boot-loader command set, why `EPS_POWER_ON`, `TTC_PA_ON` and `TTC_DEPLOY_ANTENNA` are accepted while `sw_image` = 0 but `AOCS_SET_MODE` is not.

---

## Answers

**1.1** (a) FPGA or a payload processor: bit-level throughput on 20 MB per image; the OBC processor would carry tens of seconds of load per image. (b) In the sensor's own processor or logic: latency and throughput at 10 Hz on a pixel array; the OBSW receives attitude quaternions. (c) Processor software: it needs context (validity, mode) and its threshold changes in flight.

**1.2** Open answer. Examples: (a) "The OBSW shall issue TM[1,1] within 1 s of receiving a valid telecommand" (T). (b) "The OBSW shall generate every enabled SID at its configured interval with no gap in the packet sequence count over 24 h" (T). (c) "The OBSW shall correct single-bit errors and report double-bit errors in RAM through event and counter 0x0319" (T, A). (d) "From every OBC mode, the safe-mode sequence shall reach the configuration of `manual/08_fdir.md` §3 within N s of the trigger" (T in each mode). (e) "The boot loader shall fit in the 64 KiB `boot_rom` region with at least 25 % margin at CDR" (I).

**1.3** 2673.4 bit/s generation; 3079.1 bit/s channel; LOW duty 19.24 %.

**1.4** Only SID 3 (TCS, 6.7 bit/s) fits; the spare generation is 20.5 bit/s. Duty with SID 3 added: 98.4 %.

**1.5** 14 548 992 octets (13.88 MiB), 0.677 % of 2 GiB.

**1.6** 24 %.

**1.7** 800 slots; worst case 820 000 octets, typical 57 600 octets, saving 762 400 octets, 18.0 % of the total. The design loses the ability to store a full-length memory-load command in a schedule or procedure, which matters for timed patches; a variable-length pool is the usual compromise.

**1.8** The boot loader must be able to reach the ground from first contact: the power lines, the power amplifier and the antenna are needed to transmit at all, so they are in the restricted set. `AOCS_SET_MODE` needs the AOCS application, which does not run in the boot loader (`manual/04_obdh.md` §3.2), so it is rejected with 0x0006.

---

## References

Keys refer to `SOURCES.md`, where each entry gives the full citation, URL and date checked.

- [ECSS-E-40] ECSS-E-ST-40C Rev.1, *Software*, 30 April 2025.
- [ECSS-PUS] ECSS-E-ST-70-41C, *Telemetry and telecommand packet utilization*, 15 April 2016.
- [ECSS-E-70-11] ECSS-E-ST-70-11C Rev.1, *Space segment operability*, 15 October 2025.
- [NPR-7150] NASA, NPR 7150.2D, *NASA Software Engineering Requirements*, 2022 (Appendix D).
- [SOA-2026] NASA, *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, 2026, Ch. 8.
- [CCSDS-133] CCSDS 133.0-B-2, *Space Packet Protocol*, 2020.
- [CCSDS-132] CCSDS 132.0-B-3, *TM Space Data Link Protocol*, 2021.
- [CCSDS-131] CCSDS 131.0-B-5, *TM Synchronization and Channel Coding*, 2023.
- [CCSDS-231] CCSDS 231.0-B-4, *TC Synchronization and Channel Coding*, 2021.
- [CCSDS-232] CCSDS 232.0-B-4, *TC Space Data Link Protocol*, 2021.
- [GAISLER] Frontgrade Gaisler, product overview (GR712RC).
- [RTEMS-DOC] RTEMS Project, *RTEMS documentation*, release 6.3.
- From this series: D1, *Concurrent Spacecraft Design*, Ch. 12; O1, *Spacecraft Mission Operations*, Ch. 3 and NUMBER_LOG.

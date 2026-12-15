# Chapter 3 — Processors for small spacecraft

> **Recommended background.** Chapters 1 and 2 of this book. A first course in computer organisation helps; MIT OpenCourseWare 6.004, *Computation Structures*, covers datapaths, pipelining and caches at the level assumed here [MIT-6.004].

The processor is the part of the OBC that people argue about most and that matters less than they think. A modern microcontroller has more throughput than a 6U spacecraft's housekeeping and attitude software can use; what separates the candidates is how they behave when a heavy ion passes through them, how predictable their timing is, how much power they draw, what software runs on them and who has flown them before. This chapter gives the reader the vocabulary to compare processors on those terms, the published figures for the families that small spacecraft use, a method for budgeting processor load with a margin policy, and a documented trade that reconstructs the choice of processor for EOSAT-1.

## Learning outcomes

After this chapter you will be able to:

1. Distinguish instruction-set architecture from microarchitecture and explain what each means for software reuse and radiation behaviour.
2. Compare Arm Cortex-M, Cortex-R and Cortex-A class processors, the LEON (SPARC V8) line and RISC-V (NOEL-V) on throughput, determinism, power and radiation tolerance, using published figures.
3. Compute a CPU budget from task demands and a processor's DMIPS rating, with a stated margin policy.
4. Select a processor for a stated mission with a documented trade and a sensitivity analysis.

---

## 3.1 ISA and microarchitecture

An **instruction-set architecture** (ISA) is the contract between software and hardware: the instructions, the registers visible to the programmer, the memory model, the way exceptions and interrupts are taken. SPARC V8, Armv7-M and RV32I are ISAs. A **microarchitecture** is one way of building a processor that honours that contract: the pipeline depth, the caches, the branch handling, the error protection on internal memories. LEON3 and LEON4 are two microarchitectures of the SPARC V8 ISA; the RISC-V ISA has been implemented in many microarchitectures, among them Frontgrade Gaisler's NOEL-V [NOEL-V].

The distinction matters to a spacecraft team in software reuse and in radiation behaviour.

**Software reuse follows the ISA.** Compilers, operating systems, debuggers and libraries target an ISA, so a team that has flown software on one SPARC V8 processor can move to another with modest effort, and the European space software base built around the ERC32 and LEON line (RTEMS among it, which EOSAT-1 runs) carries over [ESA-uP]. Moving to a different ISA means new tools, a new board support package and a new qualification of the toolchain.

**Radiation behaviour follows the microarchitecture and the process.** Whether a particle strike in the register file is corrected, whether a cache upset is detected, and whether the device latches up depend on how the processor is built and in which silicon process. The LEON3-FT microarchitecture, for example, corrects up to four errors in a 32-bit word of its register file and up to four errors per tag or word of its caches, without timing or performance penalty [ESA-uP]. A non-fault-tolerant LEON3 runs the same software with none of that protection.

### 3.1.1 Pipelines, caches and determinism

A pipelined processor overlaps the execution of several instructions, each in a different stage. The classic teaching pipeline has five stages (fetch, decode, execute, memory access, write-back) [MIT-6.004]. ESA's description of the LEON line gives LEON2 a five-stage integer pipeline and LEON3 and LEON4 seven stages [ESA-uP]. A deeper pipeline allows a higher clock frequency for a given process, because each stage does less work, but it loses more cycles when the flow of instructions is disturbed.

The commonest disturbance is a taken branch. The processor has already fetched the instructions that follow the branch in memory by the time it knows the branch is taken; those instructions must be discarded and fetching restarted at the target. Figure 3.1 shows the effect schematically for a branch resolved in the third stage of a five-stage pipeline and in the fourth stage of a seven-stage one: two and three slots are lost respectively. Real processors reduce the loss with branch prediction (LEON4 has it [ESA-uP]) or, as SPARC does, with a delay slot: the instruction after a branch is always executed, so the compiler can put useful work there. Figure 3.1 omits these refinements to show the underlying cost.

![Figure 3.1](figures/out/fig_S6_03_1_pipelines.png)

**Figure 3.1** — Instruction flow through (a) a five-stage and (b) a seven-stage in-order pipeline when a taken branch is resolved in stage 3 and stage 4 respectively. Open boxes are slots lost to instructions fetched after the branch and discarded. Schematic; branch prediction and delay slots are omitted.

**Caches** hide the gap between a fast processor and slower external memory. The GR712RC gives each of its two cores a 16 KiB instruction cache and a 16 KiB data cache, protected by parity with correction by refetch [GR712RC]. An access that hits the cache takes a cycle or so; one that misses goes to external SRAM or SDRAM and takes several cycles more (the GR712RC's memory controller allows two to five wait states for SRAM [GR712RC]).

Caches make average performance good and worst-case performance hard to predict. The worst-case execution time (WCET) of a task depends on which of its instructions and data happen to be in the cache when it starts, which depends on what ran before it. A simple model makes the scale visible. A task of $N$ instructions on a processor with a base of $\mathrm{CPI}_0$ cycles per instruction, a miss rate $m$ per instruction and a miss penalty of $P$ cycles takes

$$t = \frac{N\left(\mathrm{CPI}_0 + m P\right)}{f}$$

at clock frequency $f$. With $N = 2 \times 10^5$, $\mathrm{CPI}_0 = 1.4$, $P = 20$ cycles and $f = 80$ MHz (illustrative values), the task takes 3.50 ms with no misses, 4.50 ms at a miss rate of 2 % and 8.50 ms at 10 %, a factor of 2.43 between a warm and a cold cache (`analysis/ch03_cpu_budget.py`). A real-time schedule must be built on the cold-cache figure, or on a measured worst case, and Chapter 14 measures it on the engineering model.

Some processors let the software lock critical code into the cache or provide a scratchpad memory with fixed timing. ESA's description of the LEON3-FT notes that it supports neither local scratchpad RAM nor cache locking [ESA-uP]. On EOSAT-1's processor, then, timing determinism comes from margin and measurement, and the CPU budget of §3.5 must carry that margin.

**Determinism** in a spacecraft computer means more than repeatable timing. It also means that the processor does not do things the software did not ask for: no speculative execution with side effects, no dynamic frequency scaling, no background microcode updates. Simple in-order pipelines such as LEON3's are favoured partly for that reason. Application processors with out-of-order execution, deep cache hierarchies and shared interconnects offer far more throughput but make the worst case much harder to bound.

### 3.1.2 Benchmarks and their limits (DMIPS, CoreMark)

Processor throughput for embedded systems is usually quoted with two synthetic benchmarks. **Dhrystone** reports DMIPS, the number of times per second the benchmark loop runs divided by the figure of a reference machine rated at one MIPS. **CoreMark** reports iterations per second of a set of list, matrix and state-machine kernels. Both are normalised by clock frequency to give DMIPS/MHz or CoreMark/MHz, which describe the microarchitecture and compiler independently of the clock.

ESA quotes 1.4 DMIPS/MHz and 1.8 CoreMark/MHz for LEON3, and 1.7 DMIPS/MHz and 2.1 CoreMark/MHz for LEON4 [ESA-uP]. For implemented LEON3-FT devices it gives the GR712RC at 100 MHz with 250 DMIPS for its two cores, the UT699 at 66 MHz with 75 DMIPS and the LEON3FT on an RTAX FPGA at 25 MHz with 20 DMIPS [ESA-uP]. Those figures give 1.25, 1.14 and 0.80 DMIPS/MHz per core respectively; the spread reflects memory systems, cache sizes and compilers more than the pipeline. Frontgrade Gaisler quotes 4.03 CoreMark/MHz for a 64-bit dual-issue NOEL-V configuration [NOEL-V].

*[Source: ESA, "Microprocessors" (page dated 17 October 2011).]*

Both benchmarks fit in a small cache and exercise mostly integer arithmetic and branches. They say little about floating-point work (attitude estimation uses a lot), about memory-bound tasks (packet stores, memory dumps), or about behaviour under interrupt load. They are useful for a first budget and for comparing processors of the same class; they do not replace a measurement of the flight software on the flight hardware. This book follows the convention of expressing task demand in DMIPS so that it can be compared with a rated capacity, and labels every such figure as an estimate until it is measured.

---

## 3.2 Commercial microcontrollers and application processors

The NASA survey of small-spacecraft avionics lists commercial OBCs built on microcontrollers, FPGA systems-on-chip and application processors, with the vendors' power and dose figures [NASA-SOA-AVIONICS] (Table 8-4). Figure 3.2 redraws a selection of those figures to show the range of options a small-spacecraft team surveys.

![Figure 3.2](figures/out/fig_S6_03_2_obc_power_tid.png)

**Figure 3.2** — Board power against the total ionising dose rating claimed by the vendor for eleven small-spacecraft OBCs, redrawn from the values in NASA SST-SOA Table 8-4 (web edition dated 19 May 2026). Colour shows the processor family; marker shape shows the level at which the dose is quoted; hollow markers are estimates or targets. Vertical bars show power ranges. The dotted line is EOSAT-1's part-level requirement of 12 krad(Si) (E4).

*[Source: NASA SST-SOA, "Small Spacecraft Avionics", Table 8-4. Vendor claims, not verified by NASA.]*

Power spans more than two orders of magnitude, from about 0.1 W for a dual-microcontroller board to 25 W for an application-processor card. The dose ratings cluster at 20 to 30 krad for commercial designs and reach 100 to 300 krad for radiation-hardened ones. And the ratings are not comparable as printed: some are system-level, some processor-level, some estimates never tested. An engineer reading such a figure asks for the test report.

### 3.2.1 Cortex-M for housekeeping and control loops

Arm's Cortex-M family covers 32-bit microcontrollers designed for deterministic real-time control: simple in-order pipelines, tightly coupled memories with fixed access time, low interrupt latency, and power in the tens to hundreds of milliwatts. Many CubeSat OBCs and most subsystem controllers use one. The survey lists, for example, a board with two Cortex-M7 microcontrollers at up to 550 MHz drawing about 0.1 W, with an estimated, untested, dose tolerance of 30 krad [NASA-SOA-AVIONICS] (Table 8-4).

Commercial microcontrollers bring very high throughput per watt, mature free toolchains and large software ecosystems. They bring two radiation weaknesses. Their memories are usually protected by parity or a simple error-correcting code at best, so the software must scrub and check. And their silicon processes are not designed against single-event latch-up, a destructive high-current state triggered by a heavy ion (Chapter 7); a latch-up-sensitive part must sit behind a current limiter that cuts its power within milliseconds and restores it (Chapter 8). The survey's description of the usual approach, commercial processor and memory with radiation-hardened supporting functions such as error-correcting codes, watchdogs, scrubbing and redundancy [NASA-SOA-AVIONICS] (§8.2.1), is a description of how to make such a part work in orbit.

### 3.2.2 Cortex-R for deterministic, lock-step control

Arm's Cortex-R family targets real-time systems that must detect their own faults, such as automotive braking and disk controllers. Members of the family can run two cores in lock-step: both execute the same instruction stream one or two cycles apart, and a comparator flags any difference in their outputs. Lock-step detects a fault within cycles but does not say which core is right; the usual response is to reset both and restart. That makes lock-step a detection mechanism to be paired with a recovery mechanism, in contrast with the triple modular redundancy of Chapter 8, which masks the fault by voting.

For a spacecraft OBC, lock-step offers fast, hardware-level detection of transient errors in the processor core, the class of fault that a watchdog catches only seconds later and only if the software stops. It does not protect the memories outside the cores, which still need error-correcting codes, and it doubles the core power.

### 3.2.3 Cortex-A and SoCs for payload processing

Application processors (Arm Cortex-A class, PowerPC) and FPGA systems-on-chip that combine Cortex-A cores with programmable logic offer hundreds of megahertz to gigahertz clock rates, memory management units for full operating systems such as Linux, and accelerators for image and signal processing. The survey lists, among others, a dual-core Cortex-A9 FPGA SoC board at 667 MHz drawing under 4 W and a Cortex-A72 card at 1.8 GHz drawing under 25 W with a 100 krad target rating [NASA-SOA-AVIONICS] (Table 8-4).

These processors are the right tool for payload data processing, on-board image compression and machine learning. As a platform OBC for a small spacecraft they bring more complexity than the job needs: external DDR memory with its own upset modes, complex boot chains, cache hierarchies whose worst case is hard to bound, and single-event functional interrupts that hang the whole device. A common pattern is therefore to pair a small, radiation-tolerant platform OBC with a powerful payload processor that the OBC can power-cycle, which is the arrangement Chapter 10 develops for EOSAT-1's payload-interface FPGA.

---

## 3.3 Space processors: the LEON line

### 3.3.1 ERC32 to LEON4: the ESA lineage

ESA has sponsored a family of SPARC processors for over three decades, and its technology pages trace the line [ESA-uP].

- **ERC32.** A radiation-tolerant SPARC V7 processor produced by TEMIC (later Atmel) first as a three-chip set and then as a single chip.
- **LEON2 and LEON2-FT.** A SPARC V8 processor with a five-stage pipeline, released as a synthesisable VHDL model. The fault-tolerant version, LEON2-FT, protects against single-event upsets in the design itself, so it does not depend on a hardened process; it was manufactured by Atmel as the AT697F on a radiation-hardened process and qualified to QML-Q.
- **LEON3 and LEON3-FT.** A SPARC V8 processor with a seven-stage pipeline, 1.4 DMIPS/MHz, distributed by Gaisler as part of its open GRLIB IP library [GRLIB]. The fault-tolerant version adds the register-file and cache protection described in §3.1. Devices built on it include the dual-core GR712RC and the single-core UT699.
- **LEON4.** A seven-stage pipeline with branch prediction, 1.7 DMIPS/MHz. ESA's Next Generation Multipurpose Processor (NGMP) puts four LEON4 cores with a shared, BCH-protected level-2 cache and Reed–Solomon-protected memory controllers on one chip.

*[Source: ESA, "Microprocessors".]*

The design philosophy that runs through the line is fault tolerance by design: protection against upsets is built into the logic (error-correcting codes on every internal memory, parity on caches with refetch) so that the processor can be built in a process chosen for latch-up immunity and dose tolerance without needing every flip-flop to be hardened.

### 3.3.2 The GR712RC

This book takes the Frontgrade Gaisler GR712RC as EOSAT-1's OBC processor [EXTENSION E1]. Manual 04 already specifies a LEON3-FT at 80 MHz (`manual/04_obdh.md` §2.1); the GR712RC is the openly documented LEON3-FT device that matches it, with a public product page and a published radiation test report. Table 3.1 lists the features that matter for this book.

**Table 3.1** — GR712RC features used in this book.

| Feature | Value | Source |
|---|---|---|
| Cores | Two LEON3FT SPARC V8, each with MMU, double-precision FPU (GRFPU), 16 KiB I-cache and 16 KiB D-cache with parity and refetch | [GR712RC] |
| Maximum frequency | 100 MHz | [GR712RC] |
| Throughput | 250 DMIPS at 100 MHz, two cores | [ESA-uP] |
| Power | 1.5 W at 80 MHz | [GR712RC] |
| On-chip memory | 192 KiB with EDAC | [GR712RC] |
| External memory EDAC | 8-bit BCH for SRAM and PROM; 16-bit Reed–Solomon for SDRAM; data bus options 8 + 7, 16, or 32 + 16 EDAC bits | [GR712RC] |
| Timers | Four 32-bit timers including a watchdog, plus two more 32-bit timers | [GR712RC] |
| Interfaces | Six SpaceWire ports (up to 200 Mbit/s; four on shared pins), two CAN 2.0B, redundant MIL-STD-1553B, six UARTs, SPI and I²C masters, Ethernet MAC, CCSDS telecommand decoder and telemetry encoder | [GR712RC] |
| Debug | Debug support unit via JTAG and SpaceWire | [GR712RC] |
| Supplies | 1.8 V and 3.3 V | [GR712RC] |
| Package and temperature | 240-pin ceramic quad flat pack; flight models −55 °C to +125 °C | [GR712RC] |
| Radiation | Up to 300 krad(Si) TID; SEL immune; heavy-ion SRAM saturation cross section about 1.6 × 10⁻⁸ cm²/bit; no latch-up observed up to an LET of 118 MeV·cm²/mg | [GR712RC], [Sturesson-2011] |
| Process | 180 nm CMOS | [GR712RC] |

*[Source: Frontgrade Gaisler GR712RC product page (read 2026-12-01); Sturesson et al., RADECS 2011.]*

Several of the GR712RC's features shape later chapters. Its two CAN 2.0B controllers match EOSAT-1's dual CAN bus directly (Chapter 6). Its SDRAM protection is a Reed–Solomon code with 16 check bits per 32 data bits, a stronger code than the (39,32) Hamming code used as the teaching example in Chapter 5; extension E2 is updated accordingly (`analysis/EXTENSIONS_ch04.md`). And it contains a watchdog timer, but a watchdog inside the processor shares the processor's clock, power and reset, and Chapter 4 therefore argues for an external watchdog as well.

The GR712RC is not the only LEON3-FT device on the market, and it is not the fastest space processor; Frontgrade Gaisler's later quad-core LEON4 and RISC-V devices offer more. Its attractions for EOSAT-1 are a power of 1.5 W that fits the 3 W board budget, interfaces that match the spacecraft, heritage on several commercial small-spacecraft OBCs (the NASA survey lists boards from at least two vendors built on it [NASA-SOA-AVIONICS], Table 8-4), and public radiation data.

---

## 3.4 RISC-V in space

### 3.4.1 The open ISA

RISC-V is an instruction-set architecture published under an open licence by RISC-V International [RISCV-UNPRIV]. Anyone may build a RISC-V processor without a licence fee, and the specification is modular: a small base integer ISA and a set of standard extensions, each named by a letter. The unprivileged specification defines the base RV32I (32-bit integer) and RV64I, and extensions including M (integer multiply and divide), A (atomic memory operations), F and D (single- and double-precision floating point) and C (compressed 16-bit instructions); the letter G abbreviates the general-purpose combination IMAFD together with the control-register and instruction-fence extensions [RISCV-UNPRIV]. A processor described as RV64GC therefore implements the 64-bit base with all of those extensions.

*[Source: RISC-V International, The RISC-V Instruction Set Manual, Volume I: Unprivileged ISA, version 20191213.]*

For space, the open ISA matters because a space agency or company can build a radiation-tolerant implementation without negotiating an architecture licence, and the software ecosystem (compilers, operating systems, verification tools) is shared with a much larger commercial market than SPARC's. The price is that radiation tolerance belongs to each implementation and the ISA guarantees none of it, so "RISC-V" on a data sheet says nothing about how the device behaves in orbit.

### 3.4.2 NOEL-V configurations and fault tolerance

Frontgrade Gaisler's NOEL-V is a family of RISC-V processor cores in 32-bit and 64-bit versions [NOEL-V]. Its configurations range from a high-performance dual-issue core with memory management, physical memory protection and hypervisor support (able to run Linux and VxWorks) down to a minimal single-issue core implementing only the I, M and A extensions without an MMU (for RTEMS-class real-time systems). The fault-tolerance features include an error-correcting code on the caches that corrects single-bit errors, detects double-bit errors and detects three- and four-bit adjacent errors, with transparent correction and hardware cache scrubbing.

An open-source version of NOEL-V is distributed under the GNU GPL as part of GRLIB, with the fault-tolerance features and the high-performance floating-point unit excluded [NOEL-V] [GRLIB]. That version can be synthesised for commercial FPGA evaluation boards and is used in Chapter 12's open-toolchain laboratory. A flight design would use the commercially licensed version with fault tolerance, either as a soft core in a radiation-tolerant FPGA or in one of the RISC-V devices now offered for space.

*[Source: Frontgrade Gaisler, NOEL-V product page (read 2026-12-01).]*

---

## 3.5 CPU budgets and margins

A CPU budget states, for each operating mode, the processor demand of every task and compares the total with the capacity, against a margin policy. It is a living document: an estimate at the preliminary design review, a measured figure at the critical design review, and a monitored telemetry value in flight.

**Capacity.** For a processor rated at $D$ DMIPS/MHz per core and run at $f$ MHz on $n$ cores, the capacity is

$$C = n\, D\, f$$

The GR712RC's 250 DMIPS at 100 MHz for two cores gives $D = 1.25$ DMIPS/MHz per core [ESA-uP]. EOSAT-1 runs its flight software on one core at 80 MHz [EXTENSION E1], so $C = 1 \times 1.25 \times 80 = 100$ DMIPS. Scaling DMIPS linearly with clock frequency assumes the benchmark is cache-resident and the memory wait states do not change in cycles; it is a good approximation for Dhrystone and a poor one for memory-bound tasks.

**Demand.** The demand of task $i$ with execution cost $e_i$ (in millions of Dhrystone-equivalent instructions per activation) and rate $r_i$ (activations per second) is $d_i = e_i r_i$, and the load is

$$U = \frac{\sum_i d_i}{C}$$

**Margin policy.** The margin policy sets the load allowed at each design stage, so that the software can grow without running out of processor. Common practice holds the estimated load to about half the capacity at the preliminary design review and tightens the allowance as estimates become measurements. This book uses a design target of 50 % at the preliminary design review as an assumption, pending the author's margin policy, and treats EOSAT-1's ground limits (yellow 85 %, red 98 %, `mcs/limits.yaml`) as operational alarms; a design target sits well below them. Manual 04 §7 explains the red limit: above 98 % the software risks starving the task that kicks the watchdog.

### 3.5.1 Worked example 3.1: EOSAT-1's CPU budget

**Inputs.**

- Capacity: 100 DMIPS, one GR712RC core at 80 MHz (above).
- Baseline demand: `obdh.yaml cpu_baseline_pct` 35 % in NOMINAL.
- Mode offsets: the simulator model adds −10 percentage points in SAFE and +20 in EMERGENCY, and runs the boot loader at 15 % (`obdh_basic.py`, read by the analysis script from the source). The model adds Gaussian noise with a standard deviation of 2 points, which this budget ignores.
- Limits: yellow 85 %, red 98 % (`mcs/limits.yaml` parameter 0x0302); design target 50 % (assumption).

**Method.** Convert each mode's load into DMIPS, compare with the design target and the yellow limit, and compute the growth each mode can absorb before reaching yellow. Then split the NOMINAL demand into tasks to show where it goes and to test one design change.

**Results.** Table 3.2 and Figure 3.3 give the budget by mode.

**Table 3.2** — EOSAT-1 OBC CPU budget by mode (one GR712RC core at 80 MHz, 100 DMIPS). Computed by `analysis/ch03_cpu_budget.py`.

| Mode | Load | Demand (DMIPS) | Margin to 50 % target (points) | Margin to yellow 85 % (points) | Growth allowed before yellow |
|---|---|---|---|---|---|
| Boot loader | 15 % | 15 | +35 | +70 | 467 % |
| SAFE | 25 % | 25 | +25 | +60 | 240 % |
| NOMINAL | 35 % | 35 | +15 | +50 | 143 % |
| EMERGENCY | 55 % | 55 | −5 | +30 | 55 % |

![Figure 3.3](figures/out/fig_S6_03_3_cpu_budget.png)

**Figure 3.3** — EOSAT-1 OBC CPU demand by mode against the 50 % design target (assumed), the 85 % yellow and 98 % red limits, and the 100 DMIPS capacity of one GR712RC core at 80 MHz. Data from `analysis/ch03_cpu_budget.py`.

NOMINAL mode uses 35 DMIPS of the 100 available and can grow by 143 % before reaching the yellow limit. A second route gives the same answer in absolute terms: the yellow limit is 85 DMIPS, and 85/35 = 2.43, a growth of 143 %.

EMERGENCY mode, at 55 %, exceeds the 50 % design target by 5 points. In the simulator the extra 20 points represent the additional monitoring and recovery work of that mode; on real hardware they would be measured. The margin to the yellow limit (30 points) is still comfortable, but the result breaks the assumed design policy in the mode where the spacecraft can least afford a processor overload. Requirement R-OBC-01 of Chapter 1 applies the 50 % figure to NOMINAL only, so the requirement as written is met; the question is whether the margin policy should cover every mode, and option (a) below would write a mode-specific value into R-OBC-01. This is recorded as design-review finding **S6-DR-03**.

> **S6-DR-03. EMERGENCY-mode CPU load exceeds the assumed 50 % design target.** 55 % against 50 % (assumed policy). *Options:* (a) accept, on the grounds that EMERGENCY is short and rare, and set a mode-specific target of 70 %; (b) reduce the EMERGENCY workload (shed non-essential monitoring, lower housekeeping rates, as SAFE does); (c) use the GR712RC's second core for FDIR in EMERGENCY, at the cost of partitioning work in S7. *Recommendation:* (a) for this edition, with (b) as the design rule for S7; revisit when measured loads exist. *Analysis:* `analysis/ch03_cpu_budget.py`; the 50 % target is an assumption until the author rules on the margin policy.

**Task split.** Table 3.3 breaks the NOMINAL 35 DMIPS into tasks. The split is an assumption made for teaching, to be replaced by the measured worst-case execution times that volume S7 produces; it sums to the configured baseline.

**Table 3.3** — Representative split of EOSAT-1's NOMINAL CPU demand (assumed; sums to `cpu_baseline_pct`).

| Task | Demand (DMIPS) | Share of capacity |
|---|---|---|
| AOCS estimation and control (1 Hz) | 10.0 | 10.0 % |
| Telecommand reception, PUS services, verification | 6.0 | 6.0 % |
| Housekeeping sampling and telemetry packet build | 4.0 | 4.0 % |
| On-board monitoring and FDIR (S12) | 4.0 | 4.0 % |
| CAN bus drivers and redundancy management | 3.0 | 3.0 % |
| Packet stores and flash writes (S15) | 3.0 | 3.0 % |
| Time management and clock discipline (S9) | 1.0 | 1.0 % |
| RTOS kernel, interrupts, background tasks | 4.0 | 4.0 % |
| **Total** | **35.0** | **35 %** |

**A design change.** Suppose the attitude engineers ask to run the control loop at 4 Hz instead of 1 Hz. If 6 of the 10 AOCS DMIPS scale with the loop rate (the control law and actuator commanding) and the rest do not (estimation at sensor rate, housekeeping), the change adds $6 \times (4 - 1) = 18$ DMIPS. NOMINAL rises to 53 % and EMERGENCY to 73 %: NOMINAL now also exceeds the 50 % target, and the change would have to be bought with a faster clock, the second core, or a reduction elsewhere.

**Sanity checks.** The task split reproduces the configured 35 % exactly (asserted in the script). The capacity figure is checked against the other LEON3-FT data points of §3.1.2: at 1.25 DMIPS/MHz the GR712RC per core lies between the UT699 (1.14) and the non-fault-tolerant LEON3 figure (1.4), as one would expect for a fault-tolerant device with a good memory system. At the GR712RC's maximum 100 MHz one core would give 125 DMIPS and the NOMINAL load would fall to 28 %; running at 80 MHz trades that margin for the power figure of Table 3.1.

**Power per DMIPS.** At 1.5 W for the device at 80 MHz [GR712RC], the GR712RC delivers 133 DMIPS/W if both cores work and 67 DMIPS/W if only one does. The second core costs little extra power, so using it for a partitioned function (option (c) of S6-DR-03) is attractive once the software team can support it.

---

## 3.6 Selecting a processor: a trade method

Processor selection is a trade study in the sense of volume D2, with one addition: some requirements are pass/fail screens that must be applied before scoring, because no score on other criteria can compensate for failing them. For an OBC processor the usual screens are the total ionising dose with its design margin, immunity to or protection against destructive single-event effects, the operating temperature range, and the availability of the interfaces the spacecraft needs. Candidates that pass go on to weighted scoring.

### 3.6.1 Worked example 3.2: processor trade for EOSAT-1

**Candidates.** (A) A commercial Cortex-M7 microcontroller board of the kind listed in the NASA survey; (B) the GR712RC; (C) a NOEL-V soft core in a radiation-tolerant flash-based FPGA.

**Screen.** The part-level dose requirement is 12 krad(Si) [EXTENSION E4], a radiation design margin of 2 on the interim upper mission dose of 6 krad(Si). Table 3.4 applies it.

**Table 3.4** — Dose screen for the three candidates (requirement ≥ 12 krad(Si)). Computed by `analysis/ch03_processor_trade.py`.

| Candidate | Dose figure | Basis | Margin on 6 krad | Screen |
|---|---|---|---|---|
| A Cortex-M7 board | 30 krad | Estimated, not tested (NASA Table 8-4) | 5 | Pass, conditional on test |
| B GR712RC | 300 krad(Si) | Device data [GR712RC] | 50 | Pass |
| C NOEL-V in flash FPGA | depends on the FPGA | The open GPL core excludes fault-tolerance features [NOEL-V] | to be determined | Pass, conditional on device choice |

Candidate A passes only on an estimate, and its latch-up behaviour is unknown; a project choosing it would budget for a heavy-ion test and a latch-up protection circuit. Candidate C's dose tolerance is that of the FPGA chosen, and it would need the commercially licensed fault-tolerant version of the core.

**Criteria, weights and scores.** Table 3.5 gives the weighted scoring. Radiation evidence carries the largest weight because EOSAT-1's design life of three years and its pass through the South Atlantic Anomaly several times a day make single-event effects a frequent event (Chapter 7).

**Table 3.5** — Weighted processor trade for EOSAT-1 (scores 1 to 5). Computed by `analysis/ch03_processor_trade.py`.

| Criterion | Weight | A Cortex-M7 | B GR712RC | C NOEL-V in FPGA | Evidence |
|---|---|---|---|---|---|
| Radiation (TID, SEL, SEU evidence) | 0.25 | 2 | 5 | 4 | A: estimated dose, untested, latch-up unknown; B: 300 krad, SEL immune, published heavy-ion data; C: depends on FPGA, fault-tolerant core available under licence |
| Throughput | 0.15 | 5 | 3 | 3 | A: up to 550 MHz; B: 100 DMIPS per core at 80 MHz; C: soft core at FPGA clock rates |
| Power | 0.15 | 5 | 3 | 3 | A: about 0.1 W board; B: 1.5 W device; C: FPGA static plus dynamic power |
| Software and toolchain fit | 0.15 | 4 | 5 | 4 | B: SPARC V8 with RTEMS, as manual 04 specifies; A and C: mature GCC toolchains, new board support |
| Flight heritage | 0.15 | 3 | 5 | 2 | B: several commercial OBC boards (NASA Table 8-4); A: commercial boards, limited data; C: few flights as a platform OBC |
| Cost and lead time | 0.15 | 5 | 2 | 3 | A: commercial parts; B: space-grade ceramic device; C: radiation-tolerant FPGA plus core licence |
| **Weighted score** | 1.00 | **3.80** | **3.95** | **3.25** | |

The GR712RC leads with 3.95, the Cortex-M7 board follows closely with 3.80, and the NOEL-V option trails at 3.25.

**Sensitivity.** The result is close, and the sensitivity analysis says how close.

- With the other weights scaled proportionally, the GR712RC leads the Cortex-M7 only while the radiation weight is at least 0.211. The baseline 0.25 is not far above.
- Of the twelve one-at-a-time ±20 % perturbations, one changes the leader: reducing the radiation weight by 20 % puts the Cortex-M7 ahead.
- Drawing 100 000 weight sets from a Dirichlet distribution centred on the baseline (concentration 50), the GR712RC wins 67.6 % and the Cortex-M7 32.4 %; the NOEL-V option never wins.

**Interpretation.** For a mission that weights radiation evidence and heritage as EOSAT-1 does, the GR712RC edges out a commercial microcontroller, and the margin depends on how much the team values that evidence. The trade makes no claim about which processor is better in general. A team with the budget for heavy-ion testing and a careful latch-up protection design could reasonably choose the Cortex-M7, gaining throughput, power and cost. Heritage and cost hold the NOEL-V option back, while its technology scores well; its score would rise for a mission that already flies a radiation-tolerant FPGA for other reasons, which Chapter 10 examines for the payload interface.

A good trade record keeps the rejected alternatives and the reasons, so that if the requirements change (a longer life, a higher orbit, a lower budget) the decision can be revisited without starting again. Table 3.5 and its sensitivity are that record for EOSAT-1.

**Sanity check.** The screen and the scores are consistent with the survey's description of practice: commercial processors with radiation-hardened supporting functions as the default for small spacecraft, radiation-hardened processors where the mission or the risk posture demands them [NASA-SOA-AVIONICS] (§8.2.1). EOSAT-1's manual chose the second; the trade shows the choice is defensible but not forced.

### 3.6.2 What arrives with a bought computer

The trade above compares processors. A team that buys its OBC as a finished board buys more than a processor, and the comparison gains a criterion. The software that comes with the board, and the terms it comes under, decide how much of the flight software the team can write, change and publish. Table 3.6 sorts the offerings by kind.

**Table 3.6** — What is delivered with a bought on-board computer, by kind of offering.

| Kind of offering | Processor tier | Operating system as delivered | Software delivered | What to ask before ordering |
|---|---|---|---|---|
| Microcontroller board with the maker's software development kit | Cortex-M class or another microcontroller | a real-time kernel, FreeRTOS in most of the cases found | board support, peripheral drivers and often libraries for the same maker's other units, under the maker's licence; some libraries as binaries with headers | whether the libraries come as source; whether drivers the team writes against them may be published; which toolchain versions are supported |
| Linux computer on an application processor or an FPGA system-on-chip | Cortex-A class | Linux | the maker's distribution and board support package; user-space code is the team's own | the terms of the board support package and of any logic in the FPGA; who maintains the kernel through the mission |
| Bus controller delivered with the maker's firmware | microcontroller | the maker's firmware, delivered as images | a documented protocol by which a payload talks to it | whether any user code runs on the computer at all; whether the firmware can be changed after delivery, and by whom |
| Open-hardware computer | either tier | FreeRTOS, Linux or an interpreter, by project | everything, under open licences that differ by project and may be reciprocal | flight heritage; who will support the design |

*[Source: makers' public pages and open repositories read for the series in December 2026; the open examples include the OreSat C3 card (Linux, GPL-3.0 software) and the AcubeSAT on-board computer (FreeRTOS) [ORESAT], [ACUBESAT-OBC]. The licence terms of makers' development kits were mostly not readable from public pages, so the entries under "Software delivered" and "What to ask before ordering" in the first three rows are to be confirmed with each maker `[ASSUMPTION]`.]*

The processor tiers that recur are a microcontroller with a real-time kernel and an Arm computer running Linux. Flight software that is meant to move between boards is written for one of those tiers through a hardware abstraction layer, and a computer delivered with closed firmware is better treated as a unit behind its protocol than as a host for the team's code. S7, *Flight Software*, Chapter 4, takes up the operating systems and frameworks. EOSAT-1's GR712RC is outside the table, because it is a part the project builds a board around (Section 3.3.2), with open toolchains and a board support package the team writes.

---

## Summary

The ISA fixes the software ecosystem and the microarchitecture and process fix the radiation behaviour; LEON3-FT, for example, corrects multiple errors in its register file and caches by design. Pipelines and caches raise average throughput but make worst-case timing depend on cache state, and the LEON3-FT offers neither cache locking nor scratchpad memory, so EOSAT-1's timing margin comes from budget and measurement. DMIPS and CoreMark ratings give a first comparison of processors and a capacity for CPU budgets, but they do not replace measurement of the flight software.

Commercial Cortex-M, Cortex-R and Cortex-A class processors offer high throughput per watt and large ecosystems but need external protection against latch-up and memory upsets; the LEON line builds that protection in; RISC-V brings an open ISA whose radiation tolerance depends on each implementation, such as NOEL-V. EOSAT-1's OBC, taken here as a GR712RC run on one core at 80 MHz, has 100 DMIPS of capacity against 35 DMIPS of NOMINAL demand; EMERGENCY mode at 55 % exceeds an assumed 50 % design target (finding S6-DR-03). A screened, weighted trade puts the GR712RC narrowly ahead of a commercial Cortex-M7 board, 3.95 to 3.80, with the lead depending on the weight given to radiation evidence.

---

## Problems

**3.1** A GR712RC core is rated at 1.25 DMIPS/MHz. What is its capacity at 66 MHz, and what assumption does the scaling make?
*Answer:* 82.5 DMIPS. It assumes the benchmark runs from cache and that memory wait states, counted in cycles, do not change with clock frequency.

**3.2** EOSAT-1's attitude loop moves from 1 Hz to 4 Hz, and 6 of the 10 AOCS DMIPS scale with the loop rate. What are the new NOMINAL and EMERGENCY loads? Which limits are exceeded?
*Answer:* 53 % and 73 %; NOMINAL now exceeds the 50 % design target as well; both stay below the 85 % yellow limit.

**3.3** A task of $2 \times 10^5$ instructions runs on an 80 MHz core with $\mathrm{CPI}_0 = 1.4$ and a 20-cycle miss penalty. Compute its execution time at miss rates of 2 % and 10 % per instruction. Which figure belongs in the schedulability analysis?
*Answer:* 4.50 ms and 8.50 ms; the cold-cache (10 %) figure or a measured worst case, because the LEON3-FT cannot lock code in its cache.

**3.4** A requirement says that a single upset in the processor core must not produce a wrong actuator command, even for one control cycle. Would you choose a lock-step Cortex-R class processor or a triple-modular-redundant LEON implementation? Justify.
*Answer:* TMR, because voting masks the fault on the cycle it occurs; lock-step detects the mismatch but cannot tell which core is right, so the output of that cycle must be discarded and the cores reset.

**3.5** Decode the RISC-V designations RV32IMAC and RV64GC.
*Answer:* RV32IMAC: 32-bit base integer with multiply/divide, atomics and compressed instructions, no floating point. RV64GC: 64-bit base with IMAFD plus the control-register and fence extensions (G), and compressed instructions.

**3.6** Compute the GR712RC's DMIPS per watt at 80 MHz using both cores and using one. Why does the one-core figure overstate the cost of the second core?
*Answer:* 133 and 67 DMIPS/W. The 1.5 W figure covers the whole device (I/O, memory controller, clock tree); the second core's share of it is small, so using it adds throughput for little extra power.

**3.7** In Table 3.5, at what weight on radiation evidence (others scaled proportionally) does the Cortex-M7 board overtake the GR712RC? What would a project need to do to justify that lower weight?
*Answer:* Below 0.211. It would need heavy-ion and proton test data on the chosen microcontroller lot and a latch-up protection circuit verified by test (Chapters 7, 8 and 14).

**3.8** If EOSAT-1's core ran at the GR712RC's maximum 100 MHz, what would the NOMINAL load be? Give one reason to keep 80 MHz anyway.
*Answer:* 28 %. Power (the 1.5 W figure is quoted at 80 MHz) and timing margin on the external memory interfaces.

**3.9** Write the structure of a heritage argument for using the GR712RC on EOSAT-1: what evidence would you collect, and what differences between the heritage missions and EOSAT-1 would you have to address?
*Answer:* Evidence: flight boards using the device (NASA Table 8-4), radiation test reports [Sturesson-2011], qualification status of the device and package, in-orbit anomaly reports. Differences to address: orbit and dose (513 km SSO, 3 years), board design and thermal environment, software and clock frequency, memory devices around the processor, and the supply chain of the specific lot.

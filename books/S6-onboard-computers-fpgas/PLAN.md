# S6 — On-board Computers: Hardware and FPGAs — Research plan

Volume S6 of the open space book series. Author and editor: Franz Newland. Licence CC BY 4.0. Plan issue 1, 2026-12-01.
Companion files: `SOURCES.md` (57 verified references, keys in square brackets below), `NUMBERS.md` (baseline numbers H1–H8), `EOSAT1_EXTENSIONS.md` (E1–E10 and inconsistencies I1–I3), `TOOLS.md`, `analysis/00_baseline_check.py`.

## Purpose and audience

S6 teaches a reader to specify, design, analyse, build and verify the computing hardware of a small spacecraft: the on-board computer (OBC) board, its processor, memories, buses and clock, the FPGAs beside it, and the measures that keep all of them working in the radiation environment of low Earth orbit. It ends where the hardware is handed to the flight-software team (S7, *Flight Software*) and to operations (O1, *Spacecraft Mission Operations*).

Readers are final-year undergraduates, graduate students and early-career engineers who have met spacecraft design in D1, *Concurrent Spacecraft Design* (Chapter 12 §12.3 sizes an OBC and its storage) and have basic digital electronics. HDL experience is not assumed; Chapter 12 starts from a counter.

The flight example is EOSAT-1's cold-redundant OBC pair (LEON3-FT at 80 MHz, 256 MB EDAC-protected RAM, 2 GB flash, dual CAN, hardware watchdog, TCXO clock with GPS discipline; manual 04, manual 12, `obdh.yaml`). Every chapter works at least one example on it, and the FPGA chapters add a payload-interface FPGA (E8) and an open-toolchain lab board (E9).

Scope boundary with S7: S6 covers everything up to and including the bootloader's hardware dependencies, memory controllers, EDAC, watchdog hardware, bus controllers and HDL design. Operating systems, scheduling, flight-software architecture, PUS service implementation and software FDIR logic belong to S7; S6 states the hardware facts S7 must respect (memory map, interrupt and timer resources, watchdog contract, time hardware).

Target length: 14 chapters plus 4 appendices, about 110 000 words (see the word total after the appendices).

## Structure

- **Part I — The computer and its parts (Ch 1–6)**
- **Part II — Surviving space and keeping time (Ch 7–9)**
- **Part III — FPGAs (Ch 10–12)**
- **Part IV — Building and proving the hardware (Ch 13–14)**
- **Appendices A–E** (files `91_` to `95_`)

Figure file names follow the brief: `figures/out/fig_S6_<ch>_<n>_<slug>.png`, drawn by `figures/scripts/fig_S6_<ch>_<n>_<slug>.py`. Analysis scripts are `analysis/<ch>_<slug>.py`; every number they print goes to `NUMBERS.md`.

---

## The volume as written (reviewer's update, 2026-12-04)

The chapters win where they and the plan below disagree (brief §9). This table records what was written; the per-chapter plan sections that follow are kept as the original research plan.

| File | Chapter | Words | Figures / tables | Worked examples | Problems |
|---|---|---|---|---|---|
| 01_obc_in_the_spacecraft.md | 1 The on-board computer in the spacecraft | 7 300 | 2 / 4 | 1.1 Requirements flow for the OBC (R-OBC-01…06) | 9 |
| 02_obc_architectures.md | 2 OBC architectures | 6 200 | 3 / 3 | 2.1 Reliability of EOSAT-1's A/B pair | 10 |
| 03_processors.md | 3 Processors for small spacecraft | 6 200 | 3 / 5 | 3.1 CPU budget; 3.2 Processor trade | 9 |
| 04_inside_the_obc_board.md | 4 Inside the OBC board | 6 900 | 3 / 2 | 4.1 Boot and recovery timeline; 4.2 Watchdog specification | 9 |
| 05_memory_and_edac.md | 5 Memory technologies and error correction | 6 800 | 3 / 2 | 5.1 SEC-DED encoding; 5.2 Memory-map audit; 5.3 HK store retention and wear | 9 |
| 06_buses_and_interfaces.md | 6 Buses and interfaces | 6 100 | 4 / 4 | 6.1 CAN bus load; 6.2 Failure isolation of CAN-A | 8 |
| 07_radiation_and_electronics.md | 7 Radiation and electronics | 5 400 | 4 / 2 | 7.1 Dose budget and RDM; 7.2 Physics SEU rate | 8 |
| 08_radiation_mitigation.md | 8 Mitigating radiation effects in OBC hardware | 6 500 | 4 / 2 | 8.1 Scrub period; 8.2 Latch-up protection; 8.3 Fault-to-telemetry map | 8 |
| 09_time_and_clocks.md | 9 Time and clocks | 6 500 | 3 / 3 | 9.1 CUC design; 9.2 Drift and sync interval; 9.3 Time-tag error budget | 8 |
| 10_fpga_technology.md | 10 FPGA technology for space | 5 600 | 3 / 2 | 10.1 The payload-interface FPGA | 6 |
| 11_fpga_radiation_design.md | 11 Designing FPGAs to survive radiation | 6 200 | 4 / 2 | 11.1 Scrub period for an SRAM alternative; 11.2 TMR overhead from synthesis | 7 |
| 12_open_fpga_toolchains.md | 12 Open FPGA toolchains in practice | 6 900 | 4 / 3 | 12.1 Watchdog in HDL; 12.2 SEC-DED (39,32) in hardware | 9 |
| 13_board_design.md | 13 Board design for space | 7 400 | 4 / 3 | 13.1 Derating the power path; 13.2 GR712RC junction temperature; 13.3 Parts-count reliability | 8 |
| 14_test_hil_handover.md | 14 Hardware test, HIL and handover | 6 600 | 3 / 4 | 14.1 Verification matrix; 14.2 Fault-injection campaign; 14.3 Ground memory check | 7 |
| 91–95 | Appendices A–E | 6 400 | – / 21 | – | – |
| 00, 99 | Front and back matter | 3 000 | – | – | – |

Total about 100 000 words, inside the brief's 70 000–120 000.

**Deviations from the plan below** (detail in CHANGES.md):

- Analysis scripts are named `chNN_<topic>.py`; several planned scripts were merged (Ch 5, 6, 7, 8). `tools/seu-scrub`, `tools/obc-budget` and `tools/fpga-lab` were not built (the tool map renames the FPGA tool T17 `fpga_flow`); every number comes from the volume's own scripts, and Appendix C lists the cases the tools must reproduce.
- Design life 3 years (series baseline) is the sizing case throughout, in place of the plan's 2-year active phase.
- Radiation inputs come from D3's dose–depth, sector and LET products (Ch 7), replacing D1's interim rule of thumb; E4's 12 krad(Si) is kept as the interim requirement with finding S6-DR-12 proposing 14 krad(Si).
- E2 settled: Reed–Solomon (32 + 16) on SDRAM as the flight code; (39,32) SEC-DED is the teaching code (Ch 5, 12) and the conservative bound (Ch 8).
- Figure substitutions: F3.2 board power vs TID (NASA SST-SOA Table 8-4); F5.x computed HK-store wear instead of a data-sheet comparison; F7.1/F7.2 from D3's IRBEM and dose–depth products; F9.1 synthetic Allan-deviation curves (no oscillator data sheet verified); F11.4 a stacked bar.
- Worked-example results that differ from the plan: WE4.1 gives 40 s / 20 s, not 50 s / 30 s (S6-DR-05); WE9.3 uses the 7.04 km/s ground-track speed; WE11.1 reports unavailability and TMR defeat probability; WE14.2 ran on the simulator's OBC model (no EM exists).
- Appendix E (design-review register) added; extension identifiers E11–E14 assigned in EOSAT1_EXTENSIONS.md to resolve clashes between chapter files.
- Figures were renumbered by the reviewer so that numbers follow the order of first appearance (Ch 1, 5, 6, 7, 9, 13); file names follow.

---

## Chapter 1 — The on-board computer in the spacecraft

**Learning outcomes.** After this chapter the reader can:
1. List the functions an OBC performs (command decoding, telemetry formatting, storage, time, control loops, FDIR) and allocate each to hardware, firmware or flight software.
2. Trace an OBC requirement from a mission requirement through the ECSS lifecycle to a verification method.
3. Read EOSAT-1's OBDH description and identify its single points of failure.
4. Name the standards families (ECSS E-50, E-20-40, Q-60, Q-70; CCSDS) that govern OBC hardware and give the NASA equivalent of each once.

**Sections.**
- 1.1 What the OBC does
  - 1.1.1 Functions and their timescales
  - 1.1.2 Hardware, firmware and software: where S6 stops and S7 starts
- 1.2 From mission need to OBC requirements
  - 1.2.1 Requirement sources: payload data, control loops, autonomy, lifetime, environment
  - 1.2.2 Verification methods for computer requirements (test, analysis, inspection, review)
- 1.3 EOSAT-1's data handling subsystem
  - 1.3.1 OBC-A and OBC-B, the watchdog and the dual CAN bus
  - 1.3.2 Telemetry and telecommand paths seen from the hardware
- 1.4 The standards map
- 1.5 How this book uses the simulator and the C2O tools

**EOSAT-1 worked example.** WE1.1 "Requirements flow for the OBC": inputs `manual/04_obdh.md` §2.1 (processor, RAM, mass memory, OS, bus), §5 HK rates (1 Hz/256 B NOMINAL, 0.1 Hz/128 B SAFE, 0.01 Hz/64 B bootloader), `fdir.yaml` OBC rules; method: derive six hardware requirements (throughput, storage, availability, time accuracy, TID, temperature) and assign a verification method to each in a verification matrix.

**Figures.** F1.1 OBC context diagram (subsystems, ground, payload) — `fig_S6_01_2_obc_context.py`, drawn with matplotlib patches from `manual/04_obdh.md` §3.6 bus table. F1.2 Function-to-implementation map (hardware/firmware/software) — same method, hand-specified YAML in `figures/data/ch01_functions.yaml`.

**Analysis scripts.** `analysis/01_hk_data_rate.py` (HK bit rates per mode from manual 04 §5; check against `telemetry/hk_structures.yaml` intervals).

**Problems (6).** (1) Compute the HK data volume per day in NOMINAL and SAFE. (2) Allocate eight listed functions to hardware or software and justify. (3) Write three verifiable OBC requirements from a given mission statement. (4) Identify single points of failure in a sketched single-string OBC. (5) Map four ECSS standards to NASA equivalents. (6) Explain why EOSAT-1's `obc_mode` is not a boot indicator (manual 04 §3).

**Sources.** [NASA-SOA-AVIONICS], [NASA-SST-SOA-2024], [ECSS-E-ST-70-41C], [CCSDS-133.0-B-2], [ECSS-E-ST-20-40C], [CubeSat101], D1 Ch 12, O1 Ch 2.

**Words.** 6 000.

---

## Chapter 2 — OBC architectures

**Learning outcomes.**
1. Compare centralised, federated and distributed avionics architectures on mass, power, harness, fault containment and integration effort.
2. Calculate the reliability of single-string, cold-redundant and hot-redundant OBC configurations with and without cross-strapping, including switch reliability and dormant failure rates.
3. Explain EOSAT-1's cold-redundant A/B pair, unit selection and bus switchover, and what each costs in telemetry and commands.
4. Carry out a weighted trade between a CAN-based and a SpaceWire-based architecture for EOSAT-1.

**Sections.**
- 2.1 Centralised, federated and distributed architectures
  - 2.1.1 The single OBC with remote I/O
  - 2.1.2 Intelligent subsystems on a shared bus
  - 2.1.3 Integrated modular avionics and partitioned SoCs
- 2.2 Redundancy schemes
  - 2.2.1 Cold, warm and hot redundancy
  - 2.2.2 Cross-strapping and the switch as a failure point
  - 2.2.3 Reliability models: series, parallel, standby with imperfect switching
- 2.3 EOSAT-1: a cold-redundant pair on a dual CAN bus
  - 2.3.1 Unit selection and switchover (OBC_SWITCH_UNIT, CTG-011)
  - 2.3.2 Bus isolation and switchover (OBC_SELECT_BUS, CTG-017)
- 2.4 Trade study: CAN versus SpaceWire for a 6U spacecraft
- 2.5 Architectures in flown small spacecraft (from the NASA state-of-the-art survey)

**EOSAT-1 worked examples.** WE2.1 "Reliability of the A/B pair over 2 years": inputs: 2-year active phase (`orbit.yaml` comment), OBC failure rate `[ASSUMPTION: λ = 2 000 FIT active, dormant factor 0.1, switch success 0.99; replaced by D4 parts-count value]`; method: standby-redundancy formula with imperfect switching, checked by Monte Carlo. WE2.2 "CAN vs SpaceWire trade": inputs E6 bus rates, `eps.yaml obc_power_w 6.0`, GR712RC interfaces [GR712RC]; method: weighted scoring with sensitivity on weights.

**Figures.** F2.1 Three architecture block diagrams — `fig_S6_02_1_architectures.py` (matplotlib, hand-specified topology YAML). F2.2 Reliability vs time for single, cold, hot redundancy — `fig_S6_02_2_redundancy_reliability.py`, data from `analysis/02_redundancy.py`. F2.3 EOSAT-1 OBDH block diagram with A/B and CAN-A/B — `fig_S6_02_3_eosat1_obdh.py` from manual 04 §2, §3.6.

**Analysis scripts.** `analysis/02_redundancy.py` (closed form and Monte Carlo), `analysis/02_trade_can_spw.py`.

**Problems (7).** Reliability of 2-of-3 voting OBCs; effect of switch reliability on cold redundancy; when hot redundancy beats cold given dormant factor; harness mass estimate for federated vs centralised; trade-weight sensitivity; failure-mode list for CAN-A stuck dominant; operator view of a unit switch (link to O1 CTG-011).

**Sources.** [NASA-SOA-AVIONICS], [ECSS-E-ST-50-15C], [ECSS-E-ST-50-12C-R1], [GR712RC], [MIL-HDBK-217F], [ESA-SpW], O1 Ch 18.

**Words.** 7 500.

---

## Chapter 3 — Processors for small spacecraft

**Learning outcomes.**
1. Distinguish instruction-set architecture from microarchitecture and explain what each means for software reuse and radiation behaviour.
2. Compare ARM Cortex-M, Cortex-R and Cortex-A, LEON (SPARC V8) and RISC-V (NOEL-V) processors on throughput, determinism, power and radiation tolerance, using published figures.
3. Compute a CPU budget from task demands and a processor's DMIPS rating, with a stated margin policy.
4. Select a processor for a stated mission with a documented trade.

**Sections.**
- 3.1 ISA and microarchitecture
  - 3.1.1 Pipelines, caches and determinism
  - 3.1.2 Benchmarks and their limits (DMIPS, CoreMark)
- 3.2 Commercial microcontrollers and application processors
  - 3.2.1 Cortex-M for housekeeping and control loops
  - 3.2.2 Cortex-R for deterministic, lock-step control
  - 3.2.3 Cortex-A and SoCs for payload processing
- 3.3 Space processors: the LEON line
  - 3.3.1 ERC32 to LEON4: the ESA lineage
  - 3.3.2 The GR712RC
- 3.4 RISC-V in space
  - 3.4.1 The open ISA
  - 3.4.2 NOEL-V configurations and fault tolerance
- 3.5 CPU budgets and margins
- 3.6 Selecting a processor: a trade method

**EOSAT-1 worked examples.** WE3.1 "CPU budget" (baseline H8): inputs `obdh.yaml cpu_baseline_pct 35`, mode loads from `obdh_basic.py` (+20 % EMERGENCY, −10 % SAFE), E1 (1.25 DMIPS/MHz/core × 80 MHz = 100 DMIPS), `mcs/limits.yaml` cpu_load yellow 85 %/red 98 %; result 35 DMIPS of 100 at baseline; check against yellow limit. WE3.2 "Processor trade for EOSAT-1": candidates Cortex-M7 COTS MCU, GR712RC, NOEL-V soft core in a flash FPGA; criteria TID/SEL, throughput, power, toolchain, heritage; inputs [GR712RC], [NOEL-V], [NASA-SOA-AVIONICS] Table 8-4 TID ranges.

**Figures.** F3.1 Five-stage vs seven-stage pipeline — `fig_S6_03_1_pipelines.py` (schematic). F3.2 Throughput vs power for published processors (scatter) — `fig_S6_03_2_dmips_power.py`, data `figures/data/ch03_processors.csv` with one source per row (manufacturer pages only). F3.3 CPU budget bar chart by mode — from `analysis/03_cpu_budget.py`.

**Analysis scripts.** `analysis/03_cpu_budget.py` (uses `tools/obc-budget`), `analysis/03_processor_trade.py`.

**Problems (8).** Convert DMIPS ratings between clock rates; CPU margin when a 4 Hz control loop is added; cache-miss effect on worst-case execution time (simple model); choose between lock-step Cortex-R and TMR LEON for a stated requirement; RISC-V extension letters decoded; power per DMIPS comparison; trade-weight sensitivity; heritage argument structure.

**Sources.** [RISCV-UNPRIV], [NOEL-V], [GRLIB], [GR712RC], [ESA-uP], [NASA-SOA-AVIONICS], [MIT-6.004].

**Words.** 8 000.

---

## Chapter 4 — Inside the OBC board

**Learning outcomes.**
1. Draw the block diagram of an OBC board: processor, memory controller, boot PROM, volatile and non-volatile memory, oscillator, reset and watchdog, power conversion, bus transceivers.
2. Describe the boot chain from power-on reset to application, and compute its timeline.
3. Specify a hardware watchdog (timeout, window, kick source, reset scope) and analyse its failure modes.
4. Design the power-on reset, supply sequencing and brown-out behaviour of an OBC.

**Sections.**
- 4.1 The board block diagram
- 4.2 Reset, supply sequencing and brown-out
- 4.3 The boot chain
  - 4.3.1 Boot PROM, primary and backup bootloaders
  - 4.3.2 Image selection, CRC check and fallback
  - 4.3.3 EOSAT-1's bootloader state machine
- 4.4 The hardware watchdog
  - 4.4.1 Simple and windowed watchdogs
  - 4.4.2 What the watchdog resets, and what it must not
  - 4.4.3 Watchdog escalation and reboot counters
- 4.5 Debug and test access (JTAG, debug UART) and how to close it for flight

**EOSAT-1 worked examples.** WE4.1 "Boot and recovery timeline" (H4b): inputs `obdh.yaml watchdog_period_ticks 30` at `sim_tick_hz 1.0`, manual 04 §3.1 auto-boot 10 s, `obdh_basic.py` 10 s CRC check, beacon interval 30 s (`hk_structures.yaml` Beacon); method: event timeline; result 50 s to application (30 s if the manual's 10 s watchdog is ruled, I2); check against simulator run with `obc_crash` injection. WE4.2 "Watchdog specification": derive timeout from the longest legitimate task gap and the CPU load limit (98 % red, manual 04 §7).

**Figures.** F4.1 OBC board block diagram — `fig_S6_04_1_board_blocks.py`. F4.2 Boot state machine (bootloader idle / CRC verify / application / failed) — `fig_S6_04_2_boot_fsm.py` from manual 04 §3.2 and `obdh_basic.py` boot states. F4.3 Timeline of a watchdog bite and recovery — `fig_S6_04_3_wd_timeline.py`, data from `analysis/04_boot_timeline.py` and a recorded simulator run.

**Analysis scripts.** `analysis/04_boot_timeline.py`.

**Problems (7).** Window-watchdog timing; reset-scope FMEA; reboot-counter logic for N consecutive vs total; supply sequencing order for a core/IO pair; brown-out threshold choice; image fallback logic table; JTAG disable verification by inspection.

**Sources.** [GR712RC], [ECSS-E-ST-20-40C], [NASA-SOA-AVIONICS], O1 Ch 17–18 (CTG-010, CTG-021), manual 04.

**Words.** 7 000.

---

## Chapter 5 — Memory technologies and error correction

**Learning outcomes.**
1. Compare SRAM, SDRAM, NOR and NAND flash, MRAM and FRAM on density, endurance, retention, power and radiation response.
2. Derive the Hamming SEC and SEC-DED codes, compute syndromes by hand, and state what BCH and Reed–Solomon codes add.
3. Lay out a memory map and size packet stores and image slots against requirements.
4. Calculate flash endurance and wear-levelling needs for a stated write load.
5. Explain PUS memory management (load, dump, check) in terms of the hardware it touches.

**Sections.**
- 5.1 Memory technologies
  - 5.1.1 Volatile: SRAM and SDRAM
  - 5.1.2 Non-volatile: NOR, NAND, MRAM, FRAM
  - 5.1.3 Endurance, retention and wear levelling
- 5.2 Error-detecting and error-correcting codes
  - 5.2.1 Parity, Hamming distance and the SEC code
  - 5.2.2 SEC-DED (39,32) step by step
  - 5.2.3 BCH, Reed–Solomon and symbol errors
  - 5.2.4 CRCs for images and telecommands
- 5.3 The memory map
  - 5.3.1 EOSAT-1's address space
  - 5.3.2 Packet stores and their sizing
  - 5.3.3 Two images and a configuration table
- 5.4 Memory management from the ground: load, dump and check
- 5.5 Case study: a flash-file-system anomaly on a planetary rover (source to be verified, SOURCES §9)

**EOSAT-1 worked examples.** WE5.1 "SEC-DED encoding of a 32-bit word" (E2): input a telemetry word; method: generator and parity-check matrices; check: exhaustive single- and double-error syndrome table from `tools/fpga-lab` software model. WE5.2 "Memory map audit" (H5a–H5c): inputs `subsystems/memory_map.yaml` regions, `mcs/pus_services.yaml` S15 stores (18 000 / 2 000 / 10 000 / 500 packets; 4 MiB / 512 KiB / 8 MiB / 256 KiB); results 14.0 MiB mapped, no overlaps, 233 B per HK slot vs 152-octet largest packet. WE5.3 "How long does the HK store last?": inputs `hk_structures.yaml` intervals and sizes, 18 000-packet circular store; result hours of history retained.

**Figures.** F5.1 Memory technology comparison chart (density vs endurance, log–log) — `fig_S6_05_1_memory_tech.py`, data `figures/data/ch05_memory_tech.csv` from public data sheets only (each row sourced). F5.2 Hamming (7,4) Venn and (39,32) parity-check matrix heat map — `fig_S6_05_2_hamming.py`, computed. F5.3 EOSAT-1 memory map to scale — `fig_S6_05_2_memory_map.py`, read from `memory_map.yaml`.

**Analysis scripts.** `analysis/05_secded.py`, `analysis/05_memory_map.py` (extends H5), `analysis/05_store_retention.py`, `analysis/05_flash_endurance.py`.

**Problems (9).** Hamming syndrome decoding by hand; minimum check bits for SEC-DED on 64-bit words; RS symbol-error capability; CRC-16 of a short telecommand (bit-serial by hand, verified by script); store retention when the AOCS report rate doubles; endurance of a 10 000-cycle flash under a given log rate; memory-map conflict detection; memory-check CRC range planning against `max_check_bytes 0x100000`; why the patch window is not the whole SDRAM (E2).

**Sources.** [Hamming-1950], [ECSS-E-ST-70-41C], [GR712RC], [NASA-SOA-AVIONICS], D1 §12.3.3, `memory/memory_map.yaml`.

**Words.** 8 500.

---

## Chapter 6 — Buses and interfaces

**Learning outcomes.**
1. Describe the physical, data-link and higher layers of CAN, I²C, SPI, UART/RS-422 and SpaceWire, and when each is used in a small spacecraft.
2. Calculate worst-case frame lengths (including bit stuffing) and bus load for a CAN network carrying periodic housekeeping.
3. Explain SpaceWire data-strobe encoding, flow control, wormhole routing and RMAP.
4. Analyse bus failure modes (stuck dominant, babbling node, I²C lock-up) and the hardware measures against them.
5. Specify a bus interface in an interface control document.

**Sections.**
- 6.1 Choosing a bus: rate, topology, fault containment, standards
- 6.2 CAN and the ECSS CANbus extension protocol
  - 6.2.1 Arbitration, frames and bit stuffing
  - 6.2.2 Bit timing, bus length and sample point
  - 6.2.3 CANopen, time distribution and redundancy (ECSS-E-ST-50-15C)
- 6.3 I²C and SPI
  - 6.3.1 I²C modes, capacitance and lock-up recovery
  - 6.3.2 SPI modes and chip-select discipline
- 6.4 UART and RS-422 point-to-point links
- 6.5 SpaceWire and RMAP
  - 6.5.1 Data-strobe encoding and link start-up
  - 6.5.2 Packets, routers and time codes
  - 6.5.3 RMAP transactions
- 6.6 Discrete and analogue interfaces
- 6.7 Writing the bus ICD

**EOSAT-1 worked examples.** WE6.1 "CAN bus load from housekeeping": inputs `telemetry/hk_structures.yaml` (11 structures; EPS 1 s, AOCS 4 s, Platform 8 s, TCS 60 s, …), E6 1 Mbit/s, 8-byte CAN payloads, worst-case stuffing; method `tools/obc-budget`; check: bound by best/worst stuffing and by summing bytes/s directly. WE6.2 "Bus failure isolation": manual 04 §3.6 procedure, `fdir.yaml obdh.can_bus_status < 1` → EMERGENCY; FMEA of CAN-A stuck dominant.

**Figures.** F6.1 CAN frame with stuff bits (bit-level diagram) — `fig_S6_06_1_can_frame.py`, computed from a real frame. F6.2 Bus load vs bit rate for EOSAT-1 HK — `fig_S6_06_2_can_load.py`. F6.3 SpaceWire data-strobe waveform — `fig_S6_06_4_ds_encoding.py`, computed from a bit string. F6.4 I²C waveform showing a stuck-low recovery with nine clocks — `fig_S6_06_3_i2c_recovery.py`.

**Analysis scripts.** `analysis/06_can_load.py`, `analysis/06_can_bit_timing.py`, `analysis/06_spw_throughput.py`.

**Problems (8).** Worst-case CAN frame bits for 0–8 data bytes; maximum CAN bus length at 1 Mbit/s and 500 kbit/s; I²C rise time vs pull-up and capacitance; RMAP overhead for a 256-byte read; SpaceWire throughput at 100 Mbit/s with 10-bit data characters; DS encoding of a given byte; babbling-idiot protection; ICD entry for the payload RS-422 link.

**Sources.** [ECSS-E-ST-50-15C], [ESA-CAN], [NXP-UM10204], [TI-SLLA070D], [ECSS-E-ST-50-12C-R1], [ECSS-E-ST-50-52C], [ESA-SpW], [GR712RC].

**Words.** 9 000.

---

## Chapter 7 — Radiation and electronics

**Learning outcomes.**
1. Describe the trapped, solar and galactic particle populations seen at 513 km SSO, including the South Atlantic Anomaly and polar-cap exposure.
2. Explain total ionising dose, displacement damage and the single-event effects (SEU, MBU, SET, SEFI, SEL, SEB, SEGR) at device level.
3. Compute an SEU rate from a Weibull cross-section curve and an LET spectrum, and a proton upset rate from a proton cross section.
4. Apply a radiation design margin and a radiation hardness assurance flow to a parts list.

**Sections.**
- 7.1 The particle environment of a sun-synchronous LEO
  - 7.1.1 Trapped protons and electrons; the SAA
  - 7.1.2 Solar particle events and galactic cosmic rays at high latitude
  - 7.1.3 Models and tools (ECSS-E-ST-10-04C, SPENVIS)
- 7.2 Cumulative effects
  - 7.2.1 Total ionising dose and shielding
  - 7.2.2 Displacement damage
- 7.3 Single-event effects
  - 7.3.1 LET, charge collection and critical charge
  - 7.3.2 Cross sections and the Weibull fit
  - 7.3.3 Rate prediction for heavy ions and protons
- 7.4 Radiation hardness assurance
  - 7.4.1 Design margins (ECSS-E-ST-10-12C)
  - 7.4.2 Part categories, lot testing and COTS (ECSS-Q-ST-60-15C)

**EOSAT-1 worked examples.** WE7.1 "Dose budget for the OBC" (H7, E4): inputs 2-year life, D1 1–3 krad/yr behind 2–3 mm Al (to be replaced by D3/SPENVIS dose–depth), GR712RC 300 krad(Si); result mission dose 2–6 krad, RDM 50–150 for the processor; follow-on: the COTS parts drive the requirement (≥ 12 krad). WE7.2 "Physics SEU rate for the GR712RC on-chip RAM": inputs σ_sat = 1.6×10⁻⁸ cm²/bit [Sturesson-2011], Weibull onset/shape (TBC, E5), SPENVIS LET spectrum for 513 km/97.39° behind 2.5 mm Al; method `tools/seu-scrub`; check: limiting case using σ_sat for all LET above onset gives an upper bound; compare with simulator training rate (H3a/H3b).

**Figures.** F7.1 Proton flux map at 513 km showing the SAA — `fig_S6_07_1_saa_map.py`, data exported from SPENVIS (input file archived). F7.2 Dose–depth curve for EOSAT-1 orbit — `fig_S6_07_2_dose_depth.py`, SPENVIS/D3 data. F7.3 Weibull cross-section curve with test points — `fig_S6_07_4_weibull.py`, parameters from E5. F7.4 SEE taxonomy diagram — `fig_S6_07_3_see_taxonomy.py`.

**Analysis scripts.** `analysis/07_tid_margin.py`, `analysis/07_seu_rate.py` (calls `tools/seu-scrub`).

**Problems (8).** Unit conversions (rad, Gy, LET in MeV·cm²/mg); dose behind different shield thicknesses from a given curve; upper-bound SEU rate from σ_sat; effect of SAA passes on daily upset distribution; RDM for a COTS regulator rated 20 krad; SEL detection current threshold; choose tests for a new COTS MCU; difference between bit cross section and device cross section.

**Sources.** [ECSS-E-ST-10-04C-R1], [ECSS-E-ST-10-12C], [ECSS-E-HB-10-12A], [ECSS-Q-ST-60-15C-R1], [SPENVIS], [LaBel-RE101], [Sturesson-2011], [GR712RC], [NASA-HDBK-4002B], D1 Ch 7 and §12.3.2.

**Words.** 9 000.

---

## Chapter 8 — Mitigating radiation effects in OBC hardware

**Learning outcomes.**
1. Model a memory protected by EDAC and periodic scrubbing, and compute the uncorrectable-error rate as a function of scrub period.
2. Explain triple modular redundancy at register, module and system level, and calculate its reliability including voter failure.
3. Design single-event latch-up protection (current sensing, fast switch-off, power cycling) and size its thresholds.
4. Place watchdogs, resets, power cycling and redundancy switching in a hardware fault-management hierarchy and map each to the telemetry an operator sees.

**Sections.**
- 8.1 A hierarchy of protection, from transistor to ground station
- 8.2 EDAC and scrubbing
  - 8.2.1 The Poisson model of word failure
  - 8.2.2 Scrub period, bandwidth and the T² law
  - 8.2.3 Multiple-bit upsets and interleaving
- 8.3 Triple modular redundancy
  - 8.3.1 Voters and their placement
  - 8.3.2 Reliability of TMR with voter and common-mode failures
- 8.4 Latch-up protection and power cycling
- 8.5 Watchdogs, resets and redundancy switching as fault management
- 8.6 What the operator sees: EOSAT-1 hardware faults in telemetry

**EOSAT-1 worked examples.** WE8.1 "How often should EOSAT-1 scrub?" (H3c–H3f): inputs simulator rate 1.5×10⁻⁴ s⁻¹ (H3a), 256 MiB SEC-DED (E2), scrub period 20 min; results mean time between uncorrectable words 1.6×10⁵ years with scrubbing, 0.7 expected words over 2 years without; bandwidth 0.07 % of SDRAM peak; checks: pair-count approximation and Monte Carlo (in NUMBERS.md); repeated with the physics rate from WE7.2. WE8.2 "Latch-up protection on the OBC line": inputs OBC board 3 W at bus voltage (`tcs.yaml`, `eps.yaml`; 28.8 V nominal battery from O1 NUMBER_LOG) `[ASSUMPTION: 3.3 V and 1.8 V point-of-load rails, latch-up current ≥ 2× nominal]`; method: threshold and response-time sizing. WE8.3 "Fault-to-telemetry map": inputs `obdh_basic.py` FailureSpecs (`watchdog_reset`, `obc_crash`, `memory_errors`, `memory_corruption`, `memory_segment_fail`), parameters 0x0319 seu_count, 0x031A scrub_progress, 0x031E mem_errors, events SEU_DETECTED, SCRUB_COMPLETE; `fdir.yaml` OBC rules.

**Figures.** F8.1 Protection hierarchy diagram — `fig_S6_08_1_hierarchy.py`. F8.2 Uncorrectable-error rate vs scrub period (log–log, simulator and physics rates) — `fig_S6_08_2_scrub_curve.py`, data `analysis/08_scrub.py`. F8.3 TMR reliability vs mission time against simplex — `fig_S6_08_3_tmr_reliability.py`. F8.4 Latch-up current trace and switch-off timing (schematic plot) — `fig_S6_08_4_sel_trace.py`.

**Analysis scripts.** `analysis/08_scrub.py` (extends H3, uses `tools/seu-scrub`), `analysis/08_tmr.py`, `analysis/08_sel_threshold.py`.

**Problems (8).** Scrub period for a target MTBF; effect of 2-bit MBU fraction with and without interleaving; TMR crossover time vs simplex; voter failure rate that cancels TMR gain; SEL threshold with in-rush current; reboot-counter design for 3 consecutive vs 5 total (I3); map a new fault to telemetry; when power cycling clears a SEFI.

**Sources.** [ECSS-E-HB-20-40A], [Hamming-1950], [ECSS-E-ST-10-12C], [NASA-SOA-AVIONICS], [Sturesson-2011], [GR712RC], O1 Ch 17–18.

**Words.** 8 500.

---

## Chapter 9 — Time and clocks

**Learning outcomes.**
1. Compare quartz oscillators (XO, TCXO, OCXO) and chip-scale atomic clocks on stability, power and radiation, and read an Allan deviation plot.
2. Encode and decode CCSDS CUC time, choose field widths for a mission and compute resolution and rollover.
3. Build a time-error budget from oscillator drift, synchronisation method, correlation error and quantisation.
4. Explain GPS time discipline, holdover and the hardware for pulse-per-second distribution.
5. Explain why time tags fire early or late when the on-board clock drifts, and size the synchronisation interval.

**Sections.**
- 9.1 Oscillators
  - 9.1.1 Frequency offset, drift, ageing and temperature
  - 9.1.2 Stability measures and Allan deviation
- 9.2 On-board time codes
  - 9.2.1 CUC and CDS (CCSDS 301.0-B-4)
  - 9.2.2 Epochs, TAI, UTC and leap seconds
  - 9.2.3 EOSAT-1's 4+2-octet CUC from J2000
- 9.3 Synchronisation
  - 9.3.1 Ground time correlation
  - 9.3.2 GPS discipline, PPS and holdover
  - 9.3.3 Time distribution on CAN and SpaceWire
- 9.4 The time-error budget
- 9.5 Clock anomalies seen from the ground

**EOSAT-1 worked examples.** WE9.1 "Drift and synchronisation interval" (H1a–H1d): inputs `obdh.yaml` 12 ppm ± 4 ppm, 500 ppm failure, 1 s event threshold; results 1.04 s/day nominal, 0.35–1.73 s/day unit spread, 43.2 s/day failed, 23.1 h to 1 s. WE9.2 "CUC field design" (H2a/H2b): inputs manual 12 §3, `mission.yaml time_epoch`; results 15.26 µs resolution, rollover 7 Feb 2136. WE9.3 "Time-tag error budget for an imaging pass": inputs drift, correlation error `[ASSUMPTION: 10 ms ground correlation]`, AOCS 5 s SAFE_BOOT jump rule (manual 12 §7), ground-track speed from `orbit.yaml`; result along-track geolocation error from clock error.

**Figures.** F9.1 Allan deviation sketch for XO/TCXO/OCXO/CSAC classes — `fig_S6_09_1_adev.py`, values from public data sheets (sourced in CSV). F9.2 Offset vs time with ground syncs, GPS discipline and holdover — `fig_S6_09_3_offset_timeline.py`, generated by stepping the simulator's clock rule. F9.3 CUC P-field and T-field layout — `fig_S6_09_2_cuc_layout.py`.

**Analysis scripts.** `analysis/09_clock_budget.py` (uses `tools/obc-budget`), `analysis/09_cuc.py`.

**Problems (8).** CUC resolution and rollover for 3+1, 4+3 octets; drift after a 3-day outage; geolocation error from 1 s clock error at 7.6 km/s; holdover duration for a 100 ms requirement; decode a CUC from a hex dump; leap second handling with TAI-based CUC; detect a degraded oscillator from two correlation points; interpret "year 2000" on the console (manual 12 §8).

**Sources.** [CCSDS-301.0-B-4], [ECSS-E-ST-70-41C], [ECSS-E-ST-50-15C], [ECSS-E-ST-50-12C-R1], manual 12, O1 (NOM-008, LEOP-006).

**Words.** 7 500.

---

## Chapter 10 — FPGA technology for space

**Learning outcomes.**
1. Describe the internal architecture of an FPGA (LUTs, flip-flops, routing, block RAM, DSP, clock management, I/O) and of an FPGA SoC.
2. Compare SRAM-based, flash-based and antifuse FPGAs on configuration upsets, power-up, reprogrammability and TID.
3. Decide whether a function belongs in software, an FPGA or an ASIC with a documented trade.
4. Lay out the ECSS FPGA development lifecycle and its reviews.

**Sections.**
- 10.1 What is inside an FPGA
- 10.2 Configuration technologies
  - 10.2.1 SRAM-based: reconfigurable and upset-prone
  - 10.2.2 Flash-based: non-volatile configuration
  - 10.2.3 Antifuse: one-time programmable
- 10.3 Radiation-tolerant FPGA families and FPGA SoCs
- 10.4 Software, FPGA or ASIC?
- 10.5 The FPGA development lifecycle (ECSS-E-ST-20-40C, ECSS-Q-ST-60-03C)

**EOSAT-1 worked example.** WE10.1 "The payload-interface FPGA" (E8): inputs image 4 MB (`payload.yaml image_size_mb`), payload memory 20 GB, detector readout `[ASSUMPTION from P1: pixel rate TBC]`, power envelope `payload_power_w 5.5`; method: trade of flash (RTG4 class) vs SRAM FPGA with SEM scrubbing vs software on the OBC; criteria configuration-upset handling, power, development effort, reprogrammability in orbit.

**Figures.** F10.1 FPGA fabric schematic (CLB, routing, BRAM) — `fig_S6_10_1_fabric.py`. F10.2 Configuration technology comparison table-figure — `fig_S6_10_2_config_tech.py`. F10.3 ECSS FPGA lifecycle with reviews — `fig_S6_10_3_lifecycle.py`.

**Analysis scripts.** `analysis/10_fpga_trade.py`.

**Problems (6).** LUT count for a given function; configuration-bit count vs upset exposure; trade-weight sensitivity; which reviews a small FPGA design needs; reprogramming-in-orbit risk list; SoC partitioning of an image compressor.

**Sources.** [ECSS-E-ST-20-40C], [ECSS-Q-ST-60-03C], [ESA-MDM], [RTG4], [AMD-PG036], [NASA-SOA-AVIONICS], [MIT-6.111], [ECSS-Q-ST-60-02C] (history).

**Words.** 7 000.

---

## Chapter 11 — Designing FPGAs to survive radiation

**Learning outcomes.**
1. Explain configuration-memory upsets, user-logic upsets, SETs and SEFIs in FPGAs and their effects on a design.
2. Design configuration scrubbing (blind, readback, frame ECC) and calculate the exposure window it leaves.
3. Apply local and global TMR, and estimate area, power and timing cost.
4. Plan a fault-injection and beam-test campaign for an FPGA design.

**Sections.**
- 11.1 How radiation upsets an FPGA
- 11.2 Configuration scrubbing
  - 11.2.1 Blind and readback scrubbing
  - 11.2.2 Scrub period and the essential-bit fraction
- 11.3 TMR in FPGAs
  - 11.3.1 Local TMR of flip-flops
  - 11.3.2 Global TMR with triplicated clocks and voters
  - 11.3.3 Cost: area, power, timing
- 11.4 Protecting block RAM and state machines
- 11.5 Verifying mitigation: fault injection and beam test

**EOSAT-1 worked examples.** WE11.1 "Scrub period for an SRAM alternative to the payload FPGA": inputs configuration bits and essential-bit fraction `[ASSUMPTION from AMD/Microchip public data, to verify]`, per-bit upset rate from `tools/seu-scrub`; result probability of a functional interrupt per orbit vs scrub period. WE11.2 "TMR overhead from synthesis" — inputs `tools/fpga-lab` TMR counter on iCE40; Yosys `stat` cell counts with and without TMR; check against the ~3× + voter estimate in [ECSS-E-HB-20-40A].

**Figures.** F11.1 Configuration upset paths (diagram). F11.2 Probability of functional interrupt vs scrub period — `fig_S6_11_2_scrub_fpga.py`. F11.3 Resource overhead bars (simplex, local TMR, global TMR) — from `tools/fpga-lab` reports. F11.4 Fault-injection outcome pie (masked / corrected / failure) — from `tools/fpga-lab` simulation run.

**Analysis scripts.** `analysis/11_fpga_scrub.py`, `analysis/11_tmr_overhead.py` (parses fpga-lab output).

**Problems (7).** Essential-bit exposure; scrub bandwidth through a configuration port; voter placement on a feedback loop; TMR with a single clock domain failure; BRAM EDAC vs TMR; fault-injection sample size for 95 % confidence; beam time estimate for a target cross-section precision.

**Sources.** [ECSS-E-HB-20-40A], [ECSS-Q-HB-60-02A] (history), [AMD-PG036], [RTG4], [ECSS-E-ST-10-12C], [LaBel-2016-Protons].

**Words.** 7 500.

---

## Chapter 12 — Open FPGA toolchains in practice

**Learning outcomes.**
1. Write, simulate and verify small synchronous designs in VHDL and Verilog using GHDL, Verilator and cocotb.
2. Synthesise, place, route and generate a bitstream with Yosys, nextpnr and IceStorm, and read the resource and timing reports.
3. Prove simple safety properties of a design with SymbiYosys.
4. Inject faults in simulation and measure a mitigation's effectiveness.
5. Explain what an open flow does and does not give compared with a qualified vendor flow for a flight FPGA.

**Sections.**
- 12.1 The open flow end to end
- 12.2 HDL for flight-style design: synchronous rules, resets, clock domains
- 12.3 Simulation: GHDL, Verilator and cocotb
- 12.4 Synthesis with Yosys
- 12.5 Place and route with nextpnr; bitstreams with IceStorm
- 12.6 Formal verification with SymbiYosys
- 12.7 Lab: four blocks from the EOSAT-1 OBC
  - 12.7.1 Windowed watchdog
  - 12.7.2 SEC-DED encoder/decoder
  - 12.7.3 TMR voter and protected counter
  - 12.7.4 Memory scrub engine
- 12.8 From lab to flight: vendor tools, qualification of tools, ECSS evidence

**EOSAT-1 worked examples.** WE12.1 "The EOSAT-1 watchdog in HDL": inputs timeout from `obdh.yaml` (30 ticks; I2) scaled to a 12 MHz lab clock (E9); method: RTL, cocotb test, SBY proof "bite occurs within N+1 cycles of the last kick"; result resource count and Fmax from nextpnr. WE12.2 "SEC-DED (39,32) in hardware": same code as WE5.1; check: cocotb exhaustive single-error test and random double-error test against the Python model.

**Figures.** F12.1 Open toolchain flow diagram — `fig_S6_12_1_flow.py`. F12.2 Simulation waveform of the watchdog bite (VCD rendered) — `fig_S6_12_2_wd_wave.py`, from GHDL/Verilator VCD. F12.3 Placement view of the TMR counter on iCE40 — exported from nextpnr, rendered by script.

**Analysis scripts.** `analysis/12_fpga_reports.py` (collects Yosys/nextpnr reports from `tools/fpga-lab`).

**Problems (9).** Write a testbench for a CRC-16 block; find the clock-domain-crossing bug in a given design; reduce a design's LUT count; read a timing report and fix a failing path; write an SBY property for a voter; compare Verilator and GHDL run times; fault-injection campaign on the scrubber; open vs vendor flow evidence table; port the watchdog to a second FPGA family supported by nextpnr.

**Sources.** [Shah-2019], [Yosys-docs], [nextpnr], [IceStorm], [GHDL], [Verilator], [SBY], [cocotb], [GRLIB], [NOEL-V], [ECSS-E-ST-20-40C].

**Words.** 9 000.

---

## Chapter 13 — Board design for space

**Learning outcomes.**
1. Select EEE parts by quality level and radiation data, and justify a COTS part with screening and testing.
2. Apply derating rules to voltage, current, power and junction temperature, and compute a junction temperature from the board temperature.
3. Apply PCB design rules for space (stack-up, vias, thermal paths, conformal coating) and workmanship standards.
4. Design grounding, filtering and shielding for EMC and internal charging.
5. Estimate board reliability by parts count and state the method's limits.

**Sections.**
- 13.1 EEE parts: classes, screening and COTS
- 13.2 Derating
- 13.3 Thermal design of the board
  - 13.3.1 From structure to board to junction
  - 13.3.2 EOSAT-1's avionics stack
- 13.4 PCB design rules and assembly workmanship
- 13.5 EMC, grounding and internal charging
- 13.6 Reliability prediction and its limits
- 13.7 Design reviews for an OBC board

**EOSAT-1 worked examples.** WE13.1 "Junction temperature of the GR712RC" (E10): inputs board node 5 K above structure, τ = 525 s (H6a/H6b), structure hot case from S2 (TBC), processor 1.5 W at 80 MHz [GR712RC], package thermal resistance (TBC from data sheet); result junction temperature vs ECSS-Q-ST-30-11C derated limit; check: limiting case with zero board resistance. WE13.2 "Derating table for the OBC power path": inputs 28.8 V battery bus (O1 NUMBER_LOG), point-of-load rails `[ASSUMPTION]`; method: ECSS-Q-ST-30-11C and EEE-INST-002 side by side. WE13.3 "Parts-count reliability of one OBC": inputs part list `[ASSUMPTION: representative list]`, MIL-HDBK-217F space-flight environment factors; result λ and R(2 yr) feeding WE2.1; check against D4 tool when available.

**Figures.** F13.1 Thermal path structure → board → junction (resistor network) — `fig_S6_13_2_thermal_path.py`. F13.2 Derating curves (allowed stress vs temperature) — `fig_S6_13_1_derating.py`, redrawn from rules stated in the text (no reproduction of standard figures). F13.3 Board stack-up cross section — `fig_S6_13_3_stackup.py`.

**Analysis scripts.** `analysis/13_junction_temp.py`, `analysis/13_derating.py`, `analysis/13_parts_count.py`.

**Problems (8).** Junction temperature with a heat-sink path added; derated current of a connector contact; via current capacity; choose a COTS screening flow; internal charging risk of an ungrounded trace; ground loop on a CAN harness; parts-count with and without redundancy; review checklist items for a board CDR.

**Sources.** [ECSS-Q-ST-30-11C-R2], [EEE-INST-002], [NASA-STD-8739.10], [ECSS-Q-ST-70-12C-R1], [ECSS-Q-ST-70-61C], [NASA-STD-8739.6B], [ECSS-E-ST-20-07C-R2], [NASA-HDBK-4002B], [MIL-HDBK-217F], [Dugan-EEE-SmallSat], [ECSS-Q-ST-60-15C-R1], [CDS-14.1].

**Words.** 8 500.

---

## Chapter 14 — Hardware test, hardware-in-the-loop and handover

**Learning outcomes.**
1. Plan the verification of an OBC from board bring-up to qualification, with test levels and pass criteria.
2. Specify unit environmental tests (vibration, thermal vacuum, EMC) for an OBC from GEVS and ECSS.
3. Design a radiation test campaign (TID, heavy-ion and proton SEE) for a COTS part.
4. Build a hardware-in-the-loop test using the simulator's OBC model as the environment, and inject faults.
5. Assemble the hardware handover package for S7 and for operations (memory map, watchdog contract, time hardware, telemetry and FDIR).

**Sections.**
- 14.1 The verification plan for an OBC
- 14.2 Board bring-up and functional test
- 14.3 Environmental tests
- 14.4 Radiation testing
- 14.5 Hardware-in-the-loop and software-in-the-loop
  - 14.5.1 Test architectures
  - 14.5.2 Using the EOSAT-1 simulator as the environment
  - 14.5.3 Fault-injection campaigns
- 14.6 Handover to flight software and to operations

**EOSAT-1 worked examples.** WE14.1 "Verification matrix for the OBC": the requirements of WE1.1 with method, level and pass criterion. WE14.2 "Fault-injection campaign on the simulator": inputs injections `watchdog_reset`, `obc_crash`, `memory_corruption`, `memory_segment_fail`, `clock_drift` (500 ppm) and bus failure; method: script the simulator, record telemetry (reboot_count 0x030A, uptime 0x0308, seu_count 0x0319, mem_errors 0x031E, time_ref 0x0A13), compare with expected FDIR responses (`fdir.yaml`) and O1 contingency cards; result: pass/fail table. WE14.3 "Memory check on the ground": PUS S6 check (`memory/memory_map.yaml max_check_bytes 0x100000`) against a ground-computed CRC.

**Figures.** F14.1 Verification flow for the OBC (bring-up to acceptance) — `fig_S6_14_1_vflow.py`. F14.2 HIL architecture with the simulator — `fig_S6_14_2_hil.py`. F14.3 Telemetry traces from an injected watchdog bite and recovery — `fig_S6_14_3_injection_trace.py`, from a recorded simulator run (seeded, reproducible).

**Analysis scripts.** `analysis/14_injection_campaign.py` (drives the simulator headless), `analysis/14_test_levels.py`.

**Problems (7).** Choose test levels for a proto-flight OBC; thermal-vacuum cycle plan; proton test fluence for a target cross-section bound; HIL latency budget; write an injection test case and expected telemetry; handover checklist for S7; operator note for a new hardware failure mode.

**Sources.** [GEVS-B], [ECSS-E-ST-20-40C], [LaBel-2016-Protons], [ECSS-Q-ST-60-15C-R1], [CubeSat101], [cocotb], [Verilator], [ECSS-E-ST-70-41C], O1 Ch 15–18; V1 for system-level AIT.

**Words.** 8 000.

---

## Appendices

- **Appendix A — EOSAT-1 OBDH data sheet.** Every configuration value S6 uses, with file and key, and every extension E1–E10 marked. Generated by `analysis/A_datasheet.py` from the YAML so it cannot drift. 2 000 words.
- **Appendix B — Codes and checks reference.** Hamming SEC/SEC-DED matrices, CRC-16 definition and test vectors, CUC field tables. 2 500 words.
- **Appendix C — Tool validation cases.** The benchmark cases of `tools/seu-scrub`, `tools/obc-budget` and `tools/fpga-lab` with expected and obtained results. 2 500 words.
- **Appendix D — Glossary and acronyms.** ECSS terms with NASA equivalents. 1 500 words.
- **Appendix E — Design-review findings register** (added while drafting). Findings S6-DR-01 to S6-DR-22 with chapter, recommended option and owner; the configuration and manual inconsistencies I1–I3; shared series findings cited.

Front matter (title, preface, how to read, EOSAT-1, using the C2O tools) and back matter (About, Licence, Generative AI, Colophon) follow O1's models. 2 500 words together.

**Word total.** The chapter estimates sum to 111 000 words (6 000 + 7 500 + 8 000 + 7 000 + 8 500 + 9 000 + 9 000 + 8 500 + 7 500 + 7 000 + 7 500 + 9 000 + 8 500 + 8 000); appendices add 8 500 and front and back matter 2 500, about 122 000 in all. That is just above the brief's 120 000 ceiling, so drafting will trim to a target of about 110 000.

---

## Interfaces with other volumes

| Volume | S6 takes | S6 gives |
|---|---|---|
| D1 *Concurrent Spacecraft Design* | OBC sizing and storage method (Ch 12 §12.3), LEO TID and SEU rules of thumb (interim E4), PC/104 stack context | Detailed OBC design that replaces D1's parametric figures |
| D2 *Space Systems Engineering* | Lifecycle, reviews, verification-matrix conventions | OBC requirements and verification matrix as a worked SE example |
| D3 *Space Environment* | Particle spectra and dose–depth curve for 513 km SSO (E4, E5); environment-model descriptions | Device-level SEE rate method; request that D3 own the environment inputs to `tools/seu-scrub` |
| D4 *Product Assurance and Reliability* | Parts-count reliability tool, EEE and PA processes | OBC FMEA, derating and RHA as worked cases |
| S1 *Spacecraft Structures* | Stack mounting and unit vibration levels | OBC board mass and stiffness constraints |
| S2 *Spacecraft Thermal Control* | Board and structure temperatures (hot/cold cases) | OBC dissipation (3 W board, E1) and junction-temperature limits |
| S3 *Spacecraft Power Systems* | Bus voltage, OBC line behaviour, latch-up protection on the PDU side | OBC load profile, in-rush and SEL current thresholds |
| S4 *Attitude Determination and Control* | Control-loop rates and sensor interfaces | CPU and bus capacity for AOCS; time accuracy for attitude solution (5 s jump rule) |
| S5 *Orbit Determination, Control and Propulsion* | GPS receiver interface and PPS | Time-discipline hardware and clock budget |
| S7 *Flight Software* | Software CPU demand, OS and boot requirements | Memory map, watchdog contract, interrupt/timer resources, EDAC/scrub behaviour, time hardware, bootloader hardware facts |
| S8 *Spacecraft Communications* | TC/TM frame rates and coding at the transceiver | OBC–transceiver interface, packet framing hardware, telecommand CRC/authentication hardware |
| P1 *Optical Payloads* | Detector readout rate and data path | Payload-interface FPGA (E8) and storage path |
| P2 *RF Payloads* | SDR processing needs | FPGA SoC options and radiation mitigation for SDRs |
| V1 *Assembly, Integration and Test* | System-level AIT flow and facilities | Unit-level OBC test plan and HIL set-up |
| V2 *Launch Interfaces and Procurement* | Procurement and export-control constraints on rad-hard parts | Parts lists and lead-time risks for OBC components |
| O1 *Spacecraft Mission Operations* | OBDH telemetry, FDIR rules and contingency cards (CTG-010, -011, -016, -017, -021; EMG-003) | Hardware explanation of each OBDH anomaly; corrections I1–I3 |
| O2 *Signals from Orbit* | — | Clock stability figures relevant to Doppler and time tagging |
| O3 *Space Situational Awareness Analysis* | — | On-board time accuracy for ephemeris time tags |
| L1 *Space Law, Licensing and Export* | Export control of rad-hard processors and FPGAs | Part classes that trigger export review |
| L2 *Space Sustainability* | Passivation requirements | End-of-life OBC behaviour for disposal (safe switch-off) |

## Open questions for the author (8)

1. **Watchdog timeout and drift figure.** The configuration gives 30 s (`watchdog_period_ticks 30` at 1 Hz) and 12 ppm; manual 04 says 10 s and "< 1 ms/day" (I1, I2). Which values does S6 quote, and will manual 04 be corrected?
2. **Name the processor.** Accept the GR712RC (E1) as EOSAT-1's OBC device, run single-core at 80 MHz? It fits the manual, the 3 W board and the interfaces, and has public radiation data.
3. **RAM in the memory map.** `memory_map.yaml` shows 384 KiB of RAM against the manual's 256 MB. May S6 describe the mapped RAM as the patchable window and the 256 MiB SDRAM as the full memory (E2), and which EDAC code should it assume until the GR712RC user manual is checked?
4. **An FPGA on EOSAT-1.** Add a flash-based payload-interface FPGA (E8, RTG4 class) so that Part III has a flight design? This needs P1's readout figures.
5. **Tool ownership.** Should `tools/seu-scrub` be owned by S6 with D3 supplying the environment files, or by D3? Who owns the 513 km dose–depth curve?
6. **HDL and lab board.** VHDL first (ESA practice, GRLIB) or Verilog first (best open-tool support), and is an iCE40 board acceptable as the lab target (E9)?
7. **Simulator SEU model.** The simulator's uniform 13 upsets/day (no SAA modulation) is about 4 times D1's upper rule of thumb. Keep it as a training rate and say so in S6, or raise a simulator change request (outside S6's remit)?
8. **Overlap with V1 and S7.** Is the split proposed here right: S6 owns unit-level OBC test and HIL with the simulator; V1 owns system AIT; S7 owns OS, software FDIR and software V&V?

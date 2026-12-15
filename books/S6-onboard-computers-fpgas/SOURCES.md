# S6 — On-board Computers: Hardware and FPGAs — Sources

Every reference below was looked up on 2026-12-01 with WebSearch or WebFetch and the title, issuer or authors, date and identifier were confirmed against the publisher's own page or the document itself. "Open" means a student can read it free (ECSS documents need a free ecss.nl registration and are cited as open, per the drafting brief). Keys are used in PLAN.md and will be used in the chapters as `[KEY]`.

Format: **Key** — full citation. URL. Open/closed. Checked. Supports.

## 1. ECSS standards and handbooks

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ECSS-E-ST-50-12C-R1 | ECSS, *SpaceWire — Links, nodes, routers and networks*, ECSS-E-ST-50-12C Rev.1, 15 May 2019. | https://ecss.nl/standard/ecss-e-st-50-12c-rev-1-spacewire-links-nodes-routers-and-networks-15-may-2019/ | Open | 2026-12-01 | Ch 6: SpaceWire physical, signal (data-strobe), character, exchange, packet and network levels; routers. |
| ECSS-E-ST-50-52C | ECSS, *SpaceWire — Remote memory access protocol*, ECSS-E-ST-50-52C, 5 February 2010. | https://ecss.nl/standard/ecss-e-st-50-52c-spacewire-remote-memory-access-protocol-5-february-2010/ | Open | 2026-12-01 | Ch 6: RMAP read/write/read-modify-write; memory-mapped instruments. |
| ECSS-E-ST-50-15C | ECSS, *CANbus extension protocol*, ECSS-E-ST-50-15C, 1 May 2015. | https://ecss.nl/standard/ecss-e-st-50-15c-space-engineering-canbus-extension-protocol-1-may-2015/ | Open | 2026-12-01 | Ch 6: CAN physical layer for spacecraft, CANopen higher layer, time distribution over CAN, redundancy management (EOSAT-1 dual CAN). |
| ECSS-E-ST-20-40C | ECSS, *ASIC, FPGA and IP Core engineering*, ECSS-E-ST-20-40C, 11 October 2023. | https://ecss.nl/standard/ecss-e-st-20-40c-asic-fpga-and-ip-core-engineering-11-october-2023/ | Open | 2026-12-01 | Ch 10–12: FPGA development lifecycle, reviews, verification and documentation. |
| ECSS-Q-ST-60-03C | ECSS, *ASIC, FPGA and IP Core product assurance*, ECSS-Q-ST-60-03C, 11 October 2023. | https://ecss.nl/standard/ecss-q-st-60-03c-asic-fpga-and-ip-core-product-assurance-11-october-2023/ | Open | 2026-12-01 | Ch 10, 12: PA requirements on FPGA designs and IP reuse. |
| ECSS-E-HB-20-40A | ECSS, *Engineering techniques for radiation effects mitigation in ASICs and FPGAs handbook*, ECSS-E-HB-20-40A, 11 October 2023. | https://ecss.nl/home/ecss-e-hb-20-40a-engineering-techniques-for-radiation-effects-mitigation-in-asics-and-fpgas-handbook/ | Open | 2026-12-01 | Ch 8, 11: TMR (local, global), EDAC, scrubbing of configuration memory, SET filtering. |
| ECSS-Q-HB-60-02A | ECSS, *Techniques for radiation effects mitigation in ASICs and FPGAs handbook*, ECSS-Q-HB-60-02A, 1 September 2016. | https://ecss.nl/hbstms/ecss-q-hb-60-02a-techniques-for-radiation-effects-mitigation-in-asics-and-fpgas-handbook-1-september-2016-published/ | Open | 2026-12-01 | Ch 11: history note only (superseded by ECSS-E-HB-20-40A). |
| ECSS-Q-ST-60-02C | ECSS, *ASIC and FPGA development*, ECSS-Q-ST-60-02C, 31 July 2008. | https://ecss.nl/standard/ecss-q-st-60-02c | Open | 2026-12-01 | Ch 10: history note (replaced by E-ST-20-40C and Q-ST-60-03C); older programmes cite it. |
| ECSS-E-ST-10-12C | ECSS, *Methods for the calculation of radiation received and its effects, and a policy for design margins*, ECSS-E-ST-10-12C, 15 November 2008, Corrigendum 1, 22 February 2017. | https://ecss.nl/standard/ecss-e-st-10-12c-methods-for-the-calculation-of-radiation-received-and-its-effects-and-a-policy-for-design-margins/ | Open | 2026-12-01 | Ch 7: TID, displacement damage and SEE rate methods; radiation design margin (H7). |
| ECSS-E-HB-10-12A | ECSS, *Calculation of radiation and its effects and margin policy handbook*, ECSS-E-HB-10-12A, 17 December 2010. | https://ecss.nl/hbstms/ecss-e-hb-10-12a-calculation-of-radiation-and-its-effects-and-margin-policy-handbook/ | Open | 2026-12-01 | Ch 7: worked SEE-rate and dose methods; candidate benchmark for the seu-scrub tool. |
| ECSS-Q-ST-60-15C-R1 | ECSS, *Radiation hardness assurance — EEE components*, ECSS-Q-ST-60-15C Rev.1, 20 March 2025. | https://ecss.nl/standard/ecss-q-st-60-15c-rev-1-radiation-hardness-assurance-20-march-2025/ | Open | 2026-12-01 | Ch 7, 13: RHA process, part categorisation, lot testing. |
| ECSS-Q-ST-30-11C-R2 | ECSS, *Derating — EEE components*, ECSS-Q-ST-30-11C Rev.2, 23 June 2021. | https://ecss.nl/standard/ecss-q-st-30-11c-rev-2-derating-eee-components-23-june-2021/ | Open | 2026-12-01 | Ch 13: derating of voltage, current, power and junction temperature on the OBC board. |
| ECSS-Q-ST-70-12C-R1 | ECSS, *Design rules for printed circuit boards*, ECSS-Q-ST-70-12C Rev.1, 30 April 2025. | https://ecss.nl/standard/ecss-q-st-70-12c-rev-1-design-rules-for-printed-circuit-boards-30-april-2025/ | Open | 2026-12-01 | Ch 13: PCB stack-up, track/via rules, thermal design of boards. |
| ECSS-Q-ST-70-61C | ECSS, *High reliability assembly for surface mount and through hole connections*, ECSS-Q-ST-70-61C, 8 April 2022. | https://ecss.nl/standard/ecss-q-st-70-61c-high-reliability-assembly-for-surface-mount-and-through-hole-connections-8-april-2022/ | Open | 2026-12-01 | Ch 13: assembly and workmanship of the OBC board. |
| ECSS-E-ST-10-04C-R1 | ECSS, *Space environment*, ECSS-E-ST-10-04C Rev.1, 15 June 2020. | https://ecss.nl/standard/ecss-e-st-10-04c-rev-1-space-environment-15-june-2020/ | Open | 2026-12-01 | Ch 7: trapped-particle, solar-particle and cosmic-ray models used for dose and SEE rates. |
| ECSS-E-ST-70-41C | ECSS, *Telemetry and telecommand packet utilization*, ECSS-E-ST-70-41C, 15 April 2016. | https://ecss.nl/standard/ecss-e-st-70-41c-space-engineering-telemetry-and-telecommand-packet-utilization-15-april-2016/ | Open | 2026-12-01 | Ch 5, 9: memory management service (S6) used for memory load/dump/check; time management (S9); on-board storage (S15). |
| ECSS-E-ST-20-07C-R2 | ECSS, *Electromagnetic compatibility*, ECSS-E-ST-20-07C Rev.2, 3 January 2022. | https://ecss.nl/standard/ecss-e-st-20-07c-rev-2-electromagnetic-compatibility-3-january-2022/ | Open | 2026-12-01 | Ch 13: EMC requirements that drive OBC board grounding, filtering and harness. |

## 2. CCSDS

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| CCSDS-301.0-B-4 | CCSDS, *Time Code Formats*, Recommended Standard CCSDS 301.0-B-4 (Blue Book), Issue 4, November 2010. | https://public.ccsds.org/Pubs/301x0b4e1.pdf | Open | 2026-12-01 | Ch 9: CUC P-field and T-field, agency-defined epoch (EOSAT-1 J2000), H2a/H2b. |
| CCSDS-133.0-B-2 | CCSDS, *Space Packet Protocol*, Recommended Standard CCSDS 133.0-B-2 (Blue Book), Issue 2, June 2020, with Editorial Change 2, September 2024. | https://public.ccsds.org/Pubs/133x0b2e2.pdf | Open | 2026-12-01 | Ch 5: packet framing handled by OBC hardware/firmware; interface to S7 and S8. |

## 3. NASA standards, handbooks and reports

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| NASA-SST-SOA-2024 | Weston, S. V., Burkhard, C. D., Stupl, J. M., Ticknor, R. L., Yost, B. D., Austin, R. A., Galchenko, P., Newman, L. K., Santos Soto, L., *State-of-the-Art Small Spacecraft Technology*, NASA Technical Publication, 31 January 2025, NTRS 20250000142. | https://ntrs.nasa.gov/citations/20250000142 | Open | 2026-12-01 | Ch 1, 3: survey of small-spacecraft processors and OBCs; product TID ratings. |
| NASA-SOA-AVIONICS | NASA Small Spacecraft Systems Virtual Institute, "8.0 Small Spacecraft Avionics", *State-of-the-Art of Small Spacecraft Technology* (web edition dated 19 May 2026). | https://www.nasa.gov/smallsat-institute/sst-soa/small-spacecraft-avionics/ | Open | 2026-12-01 | Ch 1, 2, 3, 10: OBC classes (MCU, SoC, LEON3-FT, Zynq, PolarFire, RISC-V); COTS vs rad-hard; mitigation (watchdogs, power cycling, ECC, scrubbing); FPGAs for bus interfaces. |
| EEE-INST-002 | NASA Goddard Space Flight Center, *Instructions for EEE Parts Selection, Screening, Qualification, and Derating*, EEE-INST-002, NASA/TP-2003-212242, 2003 (with Addendum 1). | https://everyspec.com/NASA/NASA-General/NASA-TP-2003-212242_9495/ | Open | 2026-12-01 | Ch 13: part levels, screening, derating tables (second route to ECSS-Q-ST-30-11C). |
| NASA-STD-8739.10 | NASA, *Electrical, Electronic, and Electromechanical (EEE) Parts Assurance Standard*, NASA-STD-8739.10, baseline, 13 June 2017. | https://standards.nasa.gov/standard/NASA/NASA-STD-873910 | Open | 2026-12-01 | Ch 13: parts assurance levels; NASA equivalent of ECSS-Q-ST-60C. |
| NASA-STD-8739.6B | NASA, *Implementation Requirements for NASA Workmanship Standards*, NASA-STD-8739.6 Revision B, 4 February 2021. | https://standards.nasa.gov/standard/NASA/NASA-STD-87396 | Open | 2026-12-01 | Ch 13: workmanship (NASA equivalent of ECSS-Q-ST-70-61C). |
| NASA-HDBK-4002B | NASA, *Mitigating In-Space Charging Effects — A Guideline*, NASA-HDBK-4002B, approved 7 June 2022. | https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2022-06-07-NASA-HDBK-4002B-Approved.pdf | Open | 2026-12-01 | Ch 7, 13: internal charging of boards and cable shields; grounding of unused conductors. |
| GEVS-B | NASA Goddard Space Flight Center, *General Environmental Verification Standard (GEVS) for GSFC Flight Programs and Projects*, GSFC-STD-7000 Revision B, 28 April 2021. | https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000 | Open | 2026-12-01 | Ch 14: unit-level vibration, thermal-vacuum and EMC test levels for the OBC. |
| LaBel-RE101 | LaBel, K. A., *Radiation Effects on Electronics 101: Simple Concepts and New Challenges*, NASA Electronic Parts and Packaging (NEPP) Program, NASA GSFC, slides (April; year not printed, c. 2004). | https://nepp.nasa.gov/docuploads/392333B0-7A48-4A04-A3A72B0B1DD73343/Rad_Effects_101_WebEx.pdf | Open | 2026-12-01 | Ch 7: TID/DD/SEE taxonomy, plain-language introduction. |
| LaBel-2016-Protons | LaBel, K. A., Turflinger, T., Haas, T., George, J., Moss, S., Davis, S., Kostic, A., Wie, B., Reed, R., Guertin, S., Wert, J., Foster, C., *Team Update on North American Proton Facilities for Radiation Testing*, 2016 Microelectronics Reliability and Qualification Working Meeting, El Segundo, 9–10 February 2016, NTRS 20160001754. | https://ntrs.nasa.gov/citations/20160001754 | Open | 2026-12-01 | Ch 14: where proton SEE tests are run; test-campaign planning. |
| Dugan-EEE-SmallSat | Dugan, M. P., *EEE Parts Selection for Small Spacecraft Missions*, NASA GSFC, NEPP workshop on EEE parts for small missions, presentation (date not printed). | https://nepp.nasa.gov/workshops/eeesmallmissions/talks/11%20-%20THUR/1030%20-%20EEE%20Parts%20Selection%20for%20Small%20Spacecraft%20Missions.pdf | Open | 2026-12-01 | Ch 13: risk-based parts selection for small missions. |
| CubeSat101 | NASA CubeSat Launch Initiative (prepared by the Cal Poly CubeSat Systems Engineer Lab), *CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers*, October 2017. | https://www.nasa.gov/wp-content/uploads/2017/03/nasa_csli_cubesat_101_508.pdf | Open | 2026-12-01 | Ch 1, 14: CubeSat development flow and test expectations. |
| MIL-HDBK-217F | US Department of Defense, *Military Handbook: Reliability Prediction of Electronic Equipment*, MIL-HDBK-217F, 2 December 1991, Notice 1 (July 1992), Notice 2 (February 1995). | https://everyspec.com/MIL-HDBK/MIL-HDBK-0200-0299/MIL-HDBK-217F_14591/ | Open (public domain) | 2026-12-01 | Ch 13: parts-count reliability of the OBC board, with its known limits stated. |

## 4. ESA and other public bodies

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ESA-CAN | ESA Space Engineering and Technology, "CAN — Controller Area Network Bus" (web page). | https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Onboard_Computer_and_Data_Handling/CAN_-_Controller_Area_Network_Bus | Open | 2026-12-01 | Ch 6: CAN history (Bosch 1983/1986, CAN 2.0 1991), ECSS-E-ST-50-15 scope. |
| ESA-SpW | ESA Space Engineering and Technology, "SpaceWire" (web page). | https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Onboard_Computer_and_Data_Handling/SpaceWire | Open | 2026-12-01 | Ch 6: SpaceWire origin (late 1990s, standardised 2003); protocol family E-ST-50-51C/-52C/-53C; BepiColombo use. |
| ESA-uP | ESA Space Engineering and Technology, "Microprocessors" (web page). | https://www.esa.int/Our_Activities/Space_Engineering_Technology/Onboard_Computer_and_Data_Handling/Microprocessors | Open | 2026-12-01 | Ch 3: ERC32, LEON2-FT (AT697F), LEON3-FT (GR712RC 100 MHz, 250 DMIPS; UT699), LEON4/NGMP lineage; H8 DMIPS figure. |
| ESA-MDM | ESA Space Engineering and Technology, "Microelectronics Development Methodology" (web page). | https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Microelectronics/Microelectronics_Development_Methodology | Open | 2026-12-01 | Ch 10: ESA's FPGA/ASIC development flow in context of E-ST-20-40C. |
| SPENVIS | Royal Belgian Institute for Space Aeronomy (BIRA-IASB) for ESA, *SPENVIS — Space Environment Information System* (online tool). | https://www.spenvis.oma.be/ | Open (free registration) | 2026-12-01 | Ch 7: trapped-proton and heavy-ion spectra, dose–depth curves and SEU rates for 513 km SSO; tool cross-check. |
| CDS-14.1 | California Polytechnic State University, *CubeSat Design Specification*, Rev. 14.1, February 2022. | https://www.cubesat.org/cubesatinfo | Open | 2026-12-01 | Ch 2, 13: form factor and inhibit constraints on OBC boards (PC/104 stack context from D1). |

## 5. Manufacturer and specification documents (public downloads)

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| GR712RC | Frontgrade Gaisler, *GR712RC Dual-Core LEON3FT SPARC V8 Processor* (product page and data sheet). | https://gaisler.com/gr712rc | Open | 2026-12-01 | Ch 3, 4, 7: EOSAT-1 OBC processor [EXTENSION E1]; 100 MHz max, GRFPU, EDAC on SDRAM/SRAM/boot memory, 6 SpaceWire, 2 CAN 2.0B, 1553B, 300 krad(Si), SEL immune, 1.5 W at 80 MHz. |
| Sturesson-2011 | Sturesson, F., Gaisler, J., Ginosar, R., Liran, T., "Radiation Characterization of a Dual Core LEON3-FT Processor", RADECS 2011 proceedings (manuscript received 8 July 2011). | https://www.ee.technion.ac.il/~ran/papers/RADECS2011RadiationGR712RC.pdf | Open | 2026-12-01 | Ch 7, 8: measured GR712RC heavy-ion SRAM saturation cross section ≈ 1.6×10⁻⁸ cm²/bit, no SEL to LET 118 MeV·cm²/mg, 300 krad(Si) TID; E5. |
| NOEL-V | Frontgrade Gaisler, *NOEL-V RISC-V processor* (product page: RV32I–RV64GCH, HP/GP/MC configurations, FT caches, GPL in GRLIB). | https://gaisler.com/noelv | Open | 2026-12-01 | Ch 3, 12: RISC-V for space; open-source soft core for FPGA labs. |
| GRLIB | Frontgrade Gaisler, *GRLIB IP Library* (product page; GPL distribution with LEON3, NOEL-V, SpaceWire, CAN cores). | https://gaisler.com/grlib | Open | 2026-12-01 | Ch 12: open VHDL IP for the FPGA lab (synthesis with GHDL+Yosys). |
| RTG4 | Microchip Technology, *RTG4 Radiation-Tolerant FPGAs* (product page: fourth-generation flash-based FPGA fabric with SerDes). | https://www.microchip.com/en-us/products/fpgas-and-plds/radiation-tolerant-fpgas/rtg4-radiation-tolerant-fpgas | Open | 2026-12-01; re-read 2026-12-04 | Ch 10, 11: flash-based rad-tolerant FPGA class [EXTENSION E9]; TID > 100 krad and SEL immunity to LET > 103 MeV·cm²/mg (Ch 10 export paragraph, Appendix A). |
| AMD-PG036 | AMD, *Soft Error Mitigation Controller Product Guide*, PG036, v4.1, 1 November 2023. | https://docs.amd.com/r/en-US/pg036_sem | Open | 2026-12-01 | Ch 11: configuration-memory scrubbing on SRAM-based FPGAs. |
| NXP-UM10204 | NXP Semiconductors, *I²C-bus specification and user manual*, UM10204, Rev. 7.0, 1 October 2021. | https://www.nxp.com/docs/en/user-guide/UM10204.pdf | Open | 2026-12-01 | Ch 6: I²C modes (100 kbit/s to 3.4 Mbit/s, UFm 5 Mbit/s), arbitration, bus capacitance; I²C lock-up in CubeSats. |
| TI-SLLA070D | Soltero, M., Zhang, J., Cockril, C. (updated by Zhang, K., Kinnaird, C., Kugelstadt, T.), *RS-422 and RS-485 Standards Overview and System Configurations*, Texas Instruments application report SLLA070D, June 2002, revised May 2010. | https://www.ti.com/lit/an/slla070d/slla070d.pdf | Open | 2026-12-01 | Ch 6: RS-422 differential signalling, termination, cable length vs rate (TIA-422 itself is closed). |
| RISCV-UNPRIV | RISC-V International, *The RISC-V Instruction Set Manual, Volume I: Unprivileged ISA*, ratified document version 20191213 (A. Waterman, K. Asanović, eds.). | https://github.com/riscv/riscv-isa-manual | Open (CC BY 4.0) | 2026-12-01 | Ch 3: RV32I base, extensions; ISA vs microarchitecture. |

## 6. Open FPGA toolchain documentation

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| Shah-2019 | Shah, D., Hung, E., Wolf, C., Bazanski, S., Gisselquist, D., Milanović, M., "Yosys+nextpnr: an Open Source Framework from Verilog to Bitstream for Commercial FPGAs", arXiv:1903.10407, 2019. | https://arxiv.org/abs/1903.10407 | Open | 2026-12-01 | Ch 12: architecture of the open flow; quality-of-results comparison. |
| Yosys-docs | YosysHQ, *Yosys Open SYnthesis Suite* documentation (online, 0.x-dev edition, 2026). | https://yosyshq.readthedocs.io/projects/yosys/en/latest/ | Open | 2026-12-01 | Ch 12: synthesis passes, `synth_ice40`, `stat` resource reports used for TMR overhead (tool fpga-lab). |
| nextpnr | YosysHQ, *nextpnr — a portable FPGA place and route tool* (GitHub repository and README). | https://github.com/YosysHQ/nextpnr | Open (ISC) | 2026-12-01 | Ch 12: place and route, timing report (Fmax) for iCE40/ECP5. |
| IceStorm | YosysHQ, *Project IceStorm* (GitHub repository): documented iCE40 bitstream format and tools (icepack, iceprog, icetime). | https://github.com/YosysHQ/icestorm | Open (ISC) | 2026-12-01 | Ch 12: bitstream generation for the lab target. |
| GHDL | GHDL project, *GHDL documentation* (open-source VHDL analyser, compiler and simulator). | https://ghdl.github.io/ghdl/ | Open (GPL) | 2026-12-01 | Ch 12: simulation of VHDL (GRLIB-style) designs. |
| Verilator | Snyder, W., et al., *Verilator* (Veripool project page and user guide). | https://veripool.org/verilator | Open (LGPL/Artistic) | 2026-12-01 | Ch 12, 14: cycle-based Verilog simulation; software-in-the-loop with flight-like C++ harness. |
| SBY | YosysHQ, *SymbiYosys (sby) Documentation*. | https://yosyshq.readthedocs.io/projects/sby/en/latest/ | Open | 2026-12-01 | Ch 12: formal property checking (e.g. watchdog and TMR voter properties). |
| cocotb | cocotb contributors, *cocotb documentation* (coroutine-based co-simulation testbenches in Python, BSD licence). | https://docs.cocotb.org/en/stable/ | Open (BSD) | 2026-12-01 | Ch 12, 14: Python testbenches; fault-injection tests. |

## 7. Papers and open course material

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| Hamming-1950 | Hamming, R. W., "Error Detecting and Error Correcting Codes", *Bell System Technical Journal*, 29(2), 147–160, April 1950. | https://archive.org/details/bstj29-2-147 | Open | 2026-12-01 | Ch 5: Hamming distance, SEC and SEC-DED codes; derivation used in H3d. |
| MIT-6.004 | Terman, C., *6.004 Computation Structures*, MIT OpenCourseWare, Spring 2017, CC BY-NC-SA 4.0. | https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/ | Open | 2026-12-01 | Ch 3, 4: processor datapath, pipelining, caches, memory hierarchy (background). |
| MIT-6.111 | Chandrakasan, A., *6.111 Introductory Digital Systems Laboratory*, MIT OpenCourseWare, Spring 2006, CC BY-NC-SA 4.0. | https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/ | Open | 2026-12-01 | Ch 10, 12: FPGA design practice, FSMs, timing (background). |

Count: 57 verified references (17 ECSS, 2 CCSDS, 12 NASA/DoD, 6 ESA/public, 9 manufacturer/specification, 8 open-toolchain, 3 papers/courses).

## 8. Series and baseline documents (internal, not counted)

- EOSAT-1 configuration `sim/configs/eosat1/` at the working tree of 2026-12-01: `subsystems/obdh.yaml`, `subsystems/memory_map.yaml`, `memory/memory_map.yaml`, `subsystems/fdir.yaml`, `subsystems/tcs.yaml`, `mcs/pus_services.yaml`, `mission.yaml`, `orbit.yaml`; manuals `manual/04_obdh.md` (EOSAT1-UM-OBDH-005 Issue 2.0) and `manual/12_time_and_clocks.md` (EOSAT1-UM-TIME-012 Issue 2.0).
- O1 *Spacecraft Mission Operations*, `NUMBER_LOG.md` (baseline commit 2373ae0, 2026-11-29).
- D1 *Concurrent Spacecraft Design*, Chapter 12 §12.3 (OBDH sizing; LEO TID and SEU rules of thumb used as interim inputs in H3b and H7).

## 9. Wanted but not yet verified (do not cite until checked)

The shared web-search budget for this session ran out before these were checked. They are needed and should be verified in the next pass:

- ESCC Basic Specification 25100 (single-event effects test method) and ESCC 22900 (total dose test method), escies.org.
- ECSS-E-ST-50-51C (SpaceWire protocol identification) and ECSS-E-ST-50-53C (SpaceWire CCSDS packet transfer protocol): titles confirmed on ESA-SpW, dates not yet confirmed.
- ECSS-E-ST-50-14C (spacecraft discrete interfaces) and ECSS-E-ST-50-13C (MIL-STD-1553B interface).
- ECSS-E-ST-10-03C (testing): the ecss.nl page redirected to a maintenance page on 2026-12-01.
- Open SmallSat Conference papers (DigitalCommons@USU) on CubeSat OBC architectures, COTS radiation testing (for example Sinclair and Dyer, 2013) and in-orbit SEU statistics.
- GR712RC user manual (FTMCTRL EDAC code: BCH SEC-DED and the SDRAM Reed–Solomon option), needed to settle E2.
- Microchip RTG4 data sheet (TID, SEL, SEU figures) and a Lattice iCE40 data sheet for the lab board.
- Bosch *CAN Specification 2.0* (1991) public PDF (the copy tried was unreachable).
- NASA/JPL account of the Spirit rover flash-memory anomaly (2004) as a case study for Chapter 5.
- IS-GPS-200 current revision (GPS time and week rollover, Chapter 9); gps.gov did not name the revision letter.


## 10. References added while drafting the chapters

Merged on 2026-12-04 by the reviewer from `analysis/SOURCES_ch01.md`, `_ch05`–`_ch09` and `_ch13`, which stay in place. Verification status as recorded by the drafting agent, with the reviewer's checks in §11.

### From SOURCES_ch01.md

#### S6 — Sources added in the Chapters 1–4 drafting pass (for the editor to merge into SOURCES.md)

Format as SOURCES.md. One new reference; every other key used in Chapters 1–4 is already in SOURCES.md.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| ECSS-E-ST-10-02C-R1 | ECSS, *Verification*, ECSS-E-ST-10-02C Rev.1, 1 February 2018. | https://ecss.nl/standard/ecss-e-st-10-02c-rev-1-verification-1-february-2018/ | Open | 2026-12-01 | Ch 1 §1.2.2: the four verification methods (test, analysis, review of design, inspection; clause 5.2.2), verification levels and stages (qualification, acceptance, pre-launch, in-orbit; clause 5.2.4). Title, number and date confirmed on the ecss.nl page; clause content confirmed in a reader copy of the 2009 issue (ECSS-E-ST-10-02C, 6 March 2009, https://ecss.nl/standard/ecss-e-st-10-02c-verification/), whose clause numbering Rev.1 keeps. |

##### Facts newly drawn from sources already in SOURCES.md (re-read 2026-12-01)

- [GR712RC] product page: 16 KiB I- and D-cache per core with parity and refetch correction; 192 KiB on-chip RAM with EDAC; external EDAC 8-bit BCH (SRAM, PROM) and 16-bit Reed–Solomon (SDRAM), bus options 8+7, 16, 32+16; timer unit with four 32-bit timers including a watchdog; six SpaceWire ports (four on shared pins), two with RMAP targets; DSU via JTAG and SpaceWire; 1.8 V and 3.3 V supplies; CQFP-240; flight models −55 to +125 °C; 180 nm CMOS; GRBOOT flight boot loaders. The SOURCES.md "Supports" entry for [GR712RC] says "EDAC on SDRAM/SRAM/boot memory"; the code types above refine it (see EXTENSIONS_ch04.md).
- [ESA-uP]: LEON3 1.4 DMIPS/MHz, 1.8 CoreMark/MHz, 7-stage pipeline; LEON4 1.7 DMIPS/MHz, 2.1 CoreMark/MHz, branch prediction; LEON2 5-stage; LEON3-FT corrects up to 4 errors per 32-bit word in register file and cache; no scratchpad RAM or cache locking; GR712RC 100 MHz/250 DMIPS, UT699 66 MHz/75 DMIPS, LEON3FT-RTAX 25 MHz/20 DMIPS; ERC32 (SPARC V7, TEMIC/Atmel); AT697F QML-Q; NGMP four LEON4 cores, BCH L2, RS memory EDAC. Page dated 17 October 2011.
- [NOEL-V]: RV32/RV64; HP, GP, GP-lite, MC, MC-lite configurations; 4.03 CoreMark/MHz (HPP64); cache ECC SEC-DED plus 3/4-bit adjacent detection with hardware scrubbing; GPL version in GRLIB excludes FT and high-performance FPU.
- [NASA-SOA-AVIONICS] (web edition dated 19 May 2026): §8.1 robustness measures; §8.2 centralised vs distributed; §8.2.1 COTS-first approach with rad-hard supporting functions, TID range ~1–300 krad; §8.2.2 form factors; Table 8-2 / §8.2.5 buses; Table 8-4 OBC products (rows used in Figure 3.2: Kryten-M3, Sirius OBC, Andes OBC, SP1-S, SP0-S, CDH-110, UMCD, MA61C, CFC-400XS, SDL-25, Centaur SBC). Vendor claims, not verified by NASA.

### From SOURCES_ch05.md

#### S6 Chapter 5 — sources to merge into SOURCES.md

Format as SOURCES.md. Verified 2026-12-01 with WebSearch/WebFetch.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| JPL-Spirit-2004 | NASA Jet Propulsion Laboratory, "Mars Rover Spirit Restored to Health", news release, 1 February 2004. | https://www.jpl.nasa.gov/news/mars-rover-spirit-restored-to-health/ | Open | 2026-12-01 | Ch 5 §5.5: Spirit's repeated resets (about once an hour) attributed to software managing flash memory holding many files left from cruise; workaround mode avoiding flash; deletion of thousands of files; planned reformat and clean software reinstall. Replaces the "Spirit flash anomaly" item of SOURCES §9 (the JPL news release is the verified account; no internal-mechanism claim is drawn from it). |

Also used in Chapter 5 from SOURCES.md: [Hamming-1950], [CCSDS-133.0-B-2], [ECSS-E-ST-70-41C], [ECSS-E-HB-20-40A], [GR712RC], [Sturesson-2011] (432 128 bits incl. check bits, re-read 2026-12-01), [NASA-SOA-AVIONICS].

### From SOURCES_ch06.md

#### S6 Chapter 6 — sources to merge into SOURCES.md

Format as SOURCES.md. Verified 2026-12-01 with WebSearch/WebFetch.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| Davis-2007 | Davis, R. I., Burns, A., Bril, R. J., Lukkien, J. J., "Controller Area Network (CAN) schedulability analysis: Refuted, revisited and revised", *Real-Time Systems*, 35(3), 239–272, 2007, doi:10.1007/s11241-007-9012-7. | https://link.springer.com/article/10.1007/s11241-007-9012-7 | Open (Springer open access, CC BY-NC) | 2026-12-01 | Ch 6 §6.2.1: worst-case CAN frame length with bit stuffing, $g + 8s + 13 + \lfloor (g+8s-1)/4 \rfloor$ bits ($g$ = 34 standard, 54 extended), used for the bus-load calculation. Metadata confirmed on the publisher page and White Rose eprint 2423; the formula itself is derived in the chapter from the frame field count and checked by enumeration in `ch06_can_load.py`. |

Still wanted (not cited): Bosch *CAN Specification 2.0* public PDF; ECSS-E-ST-50-14C (discrete interfaces) — §6.6 is written without citing it.

### From SOURCES_ch07.md

#### S6 Chapter 7 — sources

No new references. Chapter 7 uses SOURCES.md keys [ECSS-E-ST-10-04C-R1], [ECSS-E-ST-10-12C], [ECSS-E-HB-10-12A], [ECSS-Q-ST-60-15C-R1], [SPENVIS], [LaBel-RE101], [Sturesson-2011], [GR712RC], [NASA-SOA-AVIONICS], [NASA-HDBK-4002B], and D3's computed products (cited as D3, *The Space Environment and Its Effects*, Chapters 6 and 7).

[Sturesson-2011] was re-read on 2026-12-01 (WebFetch of the open PDF) for: test LET range 1.1–67.7 MeV cm²/mg (CYCLONE, Louvain-la-Neuve); 6.6e-3 cm²/device saturation and 1.6e-8 cm²/bit over 432 128 bits incl. check bits; no Weibull parameters published; no SEL with Xe at 67.7 (0°) and 118 (55°) MeV cm²/mg at 125 °C; 300 krad(Si) Co-60 TID; sensitive depth 0.35 µm plus 1 µm funnel; MBE estimate 4e-13 /device/day for 34 816 words, t_acc 0.5 s; IU test 98 531 corrected and 28 residual errors. SOURCES.md's "Supports" entry for this key can be extended with these items.

### From SOURCES_ch08.md

#### S6 Chapter 8 — sources

No new references. Chapter 8 uses SOURCES.md keys [ECSS-E-HB-20-40A], [NASA-SOA-AVIONICS], [Sturesson-2011] (MBE benchmark, see SOURCES_ch07.md), [GR712RC], plus D3 Chapter 7 rates and O1 Chapters 17–18 (cards).

### From SOURCES_ch09.md

#### S6 Chapter 9 — additional source (for the editor to merge into SOURCES.md)

Format as SOURCES.md: Key — citation — URL — access — checked — supports.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| BIPM-LEAPTAB | Bureau International des Poids et Mesures (BIPM), Time Department, *Leap seconds in UTC until 31 December 2018* (table of leap seconds introduced in UTC and TAI−UTC), file `leaptab.txt`. | https://webtai.bipm.org/ftp/pub/tai/other-products/leaptab/leaptab.txt | Open | 2026-12-01 (WebSearch + WebFetch) | Ch 9 §9.2.2: leap seconds at 2006-01-01, 2009-01-01, 2012-07-01, 2015-07-01, 2017-01-01; TAI−UTC = 37 s after 2017-01-01 (32 s from 1999); five leap seconds between the EOSAT-1 epoch and T-0. |

Chapters 10 and 11 use only references already in SOURCES.md. Two checks made in this pass, recorded for the editor:

- [ECSS-E-ST-20-40C]: the ecss.nl page (fetched 2026-12-01) confirms the scope used in Ch 10 §10.5 (engineering requirements for ASIC, FPGA and IP core development; applies per monolithic die; excludes selection, procurement and use of devices). The page does not give the standard's phase or review names, so Ch 10 presents the review mapping in Figure 10.3 as a small-mission tailoring, not as the standard's text.
- [AMD-PG036]: the docs.amd.com landing page (fetched 2026-12-01) confirms only the title, version 4.1, date 2023-11-01 and that the controller detects and corrects soft errors in configuration memory. Ch 11 §11.2.1 also describes its use of the internal configuration access port and the frame error-correcting code; those details are in the product guide body, which the fetch tool could not read. The editor may wish to confirm them against the PDF.

### From SOURCES_ch13.md

#### S6 Chapters 12–14 and appendices — sources to merge into SOURCES.md

Format as SOURCES.md. Verified 2026-12-01 with WebFetch.

| Key | Citation | URL | Access | Checked | Supports |
|---|---|---|---|---|---|
| GR712RC-DS | Frontgrade Gaisler, *GR712RC Dual-Core LEON3FT SPARC V8 Processor*, data sheet, revision 2.5, 4 November 2023. | https://download.gaisler.com/products/gr712rc/doc/gr712rc-datasheet-2_5.pdf | Open | 2026-12-01 | Ch 13, 14, App. A: absolute maximum ratings (VDD 2.4 V, VDDIO 4.2 V, Tj 150 °C, Tcase −55…+125 °C, PD 6.25 W), recommended VDD 1.65–1.95 V and VDDIO 3.0–3.6 V, θJC 4 °C/W (ceramic), core power 4/10/15 mW/MHz typical (standby / one core / two cores), 6/15/24 mW/MHz maximum, static 30/50 mW; EDAC: 8-bit BCH on SRAM/PROM, 16-bit Reed–Solomon on SDRAM; CQFP-240 package. Found from the product page [GR712RC]. |

MIL-HDBK-217F [MIL-HDBK-217F]: Chapter 13 uses Notice 2 Appendix A (pages A-2 to A-11: generic failure rates, S_F column, and quality factors). The everyspec copy listed in SOURCES.md refused automated download on 2026-12-01; the pages were read from the copy of Notice 2 hosted by the University of Florence, https://www.dinfo.unifi.it/upload/sub/laboratori/labmaq/labme_1/mil_hdbk_217f_2.pdf (public-domain US Government document), which the editor may add as a second URL.

Also used in Chapters 12–14 from SOURCES.md: [Shah-2019], [Yosys-docs], [nextpnr], [IceStorm], [GHDL], [Verilator], [SBY], [cocotb], [GRLIB], [NOEL-V], [RTG4], [AMD-PG036], [ECSS-E-ST-20-40C], [ECSS-Q-ST-60-03C], [ECSS-E-HB-20-40A], [Hamming-1950], [GR712RC], [Sturesson-2011], [EEE-INST-002], [NASA-STD-8739.10], [ECSS-Q-ST-60-15C-R1], [Dugan-EEE-SmallSat], [ECSS-Q-ST-30-11C-R2], [ECSS-Q-ST-70-12C-R1], [ECSS-Q-ST-70-61C], [NASA-STD-8739.6B], [ECSS-E-ST-20-07C-R2], [NASA-HDBK-4002B], [GEVS-B], [LaBel-2016-Protons], [ECSS-E-ST-70-41C], [CCSDS-301.0-B-4], [ECSS-E-HB-10-12A].


## 11. Reviewer's source check (2026-12-04)

- **Coverage.** A scripted scan of all chapter files finds 57 distinct citation keys; every one is in this file (§1–§7 or §10). No chapter cites an item of the "wanted" list in §9.
- **[AMD-PG036]** (flagged by the Chapter 11 author as partly unconfirmed). The product guide's *Initialization* section (https://docs.amd.com/r/en-US/pg036_sem/Initialization, fetched 2026-12-04) describes the controller working through the ICAP, a first readback cycle "during which the frame-level ECC checksums are computed" and a second for the device CRC; the *Correction* section (https://docs.amd.com/r/en-US/pg036_sem/Correction) describes correction by algorithmic repair or by replacement with a partial-reconfiguration rewrite of the frame. This supports Ch 11 §11.2.1 (internal access port, frame-level code, in-place correction). Status: verified. The landing page itself (https://docs.amd.com/r/en-US/pg036_sem) could not be fetched in this session.
- **[Davis-2007].** Title, authors and DOI confirmed by WebSearch on 2026-12-04 (publisher page, White Rose eprint 2423, University of York publication page). The publisher page could not be fetched in this session, so the open-access licence stated in §10 is not re-confirmed; the White Rose eprint (https://eprints.whiterose.ac.uk/id/eprint/2423/) is a free copy, so the reference stays "Open". Status: verified.
- **[MIL-HDBK-217F].** Second URL for the open copy of Notice 2, as the Chapter 13 author recommends: https://www.dinfo.unifi.it/upload/sub/laboratori/labmaq/labme_1/mil_hdbk_217f_2.pdf (public-domain US Government document).
- No entry is marked unverified or RECHECK after this pass; no citation was removed. Wiley/Springer journal articles, Wertz/Larson and other closed works are not cited for content.

## 12. Added in the review of 15 December 2026 (from the series research; not re-opened in this pass)

These entries were taken from the research files of the GenCube project (December 2026), where each was read by text extraction, from a public preview or from a cloned repository. They were not re-opened in this pass, so the statement at the head of this file does not cover them. Each is to be re-verified (title, issuer, date, identifier) before the edition is released. No maker's pin table is reproduced from any of them.

| Key | Citation | URL | Access | Read | Supports |
|---|---|---|---|---|---|
| PC104-SPEC | PC/104 Consortium, *PC/104 Specification*, version 2.6, 2008. | https://pc104.org/wp-content/uploads/2015/02/PC104_Spec_v2_6.pdf | Open | research note 08 §4 | Ch 6 §6.8.1: board 3.550 × 3.775 in, spacing 0.600 in, ISA-bus connectors of 64 and 40 pins. |
| ISO-17981 | ISO 17981:2024, *Space systems — Cube satellite (CubeSat) interface*, first edition, 2024. | https://standards.iteh.ai/catalog/standards/iso/0e3d2262-6f4e-4a94-989e-5d7107d58a0c/iso-17981-2024 (public preview) | Closed (paid); preview only | research note 08 §4 | Ch 6 §6.8.1, Table 6.5: the common pins of the stacked style (ground H2-29 to 32, 5 V H2-25/26, 3.3 V H2-27/28, I²C H1-41/43). Full text not read; title to be confirmed on iso.org. |
| GENCUBE-GCA | GenCube project, backbone profile GC-A (`data/profiles/gc-a.yaml`) and build brief (`docs/BUILD_BRIEF.md`), 15 December 2026. | project repository | Open | read directly, 2026-12-15 | Ch 6 §6.8.3, Table 6.5 (pins, battery class 6.0–8.4 V, assumed rail tolerances, 2.0 A per pin as a working assumption, bus rules), GC-B outline; Ch 14 §14.2.1 (adapter rule: default open, no inhibit function). |
| LIBRECUBE-BOARD | LibreCube, *Board Specification*, v1.1. | https://librecube.codeberg.page/docs/standards/board_specification/ | Open | research note 08 §2.2 | Ch 6 §6.8.3: 16 mm pitch; CAN A and B at 1 Mbit/s on H1-1 to H1-4; permanent and switched 5 V lines with enables; RBF and deployment-switch lines; no I²C, no 3.3 V rail; single-cell battery pin. |
| ORESAT | Portland State Aerospace Society, *OreSat* repositories (`oresat-backplane`, `oresat-configs`, `oresat-c3-software`). | https://github.com/oresat | Open (backplane CERN-OHL-S v2; C3 software GPL-3.0) | research notes 08 §2.3, 09 §9 | Ch 6 §6.2.3 and §6.8.3: backplane with two CAN buses at 1 Mbit/s, 6.0–8.4 V battery bus, per-card power switching over I²C, shutdown line, debug connector, CANopen object dictionaries; OreSat0 launched 15 March 2022. Ch 3 Table 3.6: C3 card runs Linux. |
| LIBCSP | libcsp project, *CubeSat Space Protocol* library and its history page. | https://github.com/libcsp/libcsp ; https://libcsp.github.io/libcsp/history.html | Open (MIT) | research note 08 §4 | Ch 6 §6.9.3: version 1 header of 4 bytes with 5-bit addresses, version 2 header of 6 bytes with 14-bit addresses; versions not to be mixed on a network; extended CAN identifiers for fragmentation. |
| MOVEII-FLATSAT | MOVE-II team, TU Munich, *FlatSat* board design files. | https://github.com/JonisK/FlatSat | Open (MIT) | research note 10 §B3 | Ch 14 §14.2.1: PC/104 positions with a 0 Ω link and a test point on every pin, wider tracks on supply pins. |
| NASA-SOA-THERMAL | NASA Small Spacecraft Systems Virtual Institute, *State-of-the-Art of Small Spacecraft Technology*, "Thermal Control" chapter, 2026 edition, Table 7-6. | https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/ | Open | research note 11 §A1.1 | Ch 13 S6-DR-23: bolted-joint conductance 0.26 W/K per 4-40 screw (small stiff surfaces), taken for M3 in S2. |
| PATADIA | Patadia, *Reduced Thermal Modeling and Material Property Database for CubeSat Thermal Analysis*, MSc thesis, TU Delft. | https://repository.tudelft.nl/file/File_eec8a0bd-8532-459a-b9e7-7b1df9cbac4e | Open | research note 11 §A1.1 | Ch 13 S6-DR-23: vacuum test of a two-board stack, about 0.04 W/K for spacers and connector together; 0.05 W/K in the reduced model, 0.0125 W/K per spacer. Author's given name and year to be completed. |
| MINXSS-TB | Mason, J. P. et al., MinXSS-1 CubeSat thermal balance paper (correlated thermal model). | https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Thermal_Balance_Paper_Rev4.pdf | Open | research note 11 §A1.2 | Ch 13 S6-DR-23: 0.05 W/K board carrier to structure plate (tuned), 0.011 W/K through a board-to-board connector (calculated). Full title and journal to be completed. |
| ACUBESAT-OBC | AcubeSAT team, Aristotle University of Thessaloniki, on-board computer software repository. | https://gitlab.com/acubesat/obc/obc-software | Open | research note 09 §9 | Ch 3 Table 3.6: an open OBC on a Cortex-M7 microcontroller with FreeRTOS. Institution to be confirmed. |

Documents named in the text as the place to confirm a statement, from which no content is drawn: the Export Control List, SOR/89-202, Group 5, item 5504 (Ch 10 §10.2.2); Regulation (EU) 2021/821, Annexes I and II (Ch 10 §10.2.2); the body of ECSS-E-ST-50-15C for the status of its CANopen layer (Ch 6 §6.2.3, of which only the scope page was read by the research).

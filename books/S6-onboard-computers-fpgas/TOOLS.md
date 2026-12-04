# S6 — Tools

What volume S6 needs from software: the simulator capabilities that already exist in `sim/`, and the small C2O tools to build under `tools/<name>/` (MIT licence, README, CLI, YAML inputs, tests reproducing published or independently derivable benchmarks; drafting brief §8). There is no `tools/TOOL_MAP.md` in the repository yet (checked 2026-12-01), so no tool below is known to be owned by another volume; the shared ones are flagged for the editor.

## 1. Existing simulator capabilities used by S6

| Capability | Module (under `sim/packages/`) | What S6 uses it for | Chapters |
|---|---|---|---|
| OBC model: modes, bootloader/application images, boot CRC check, watchdog, reboot causes, cold-redundant A/B switchover, dual CAN bus status and isolation, memory segments, SEU counter, memory scrub, CPU load, OBC clock with drift, GPS discipline and holdover | `smo-simulator/src/smo_simulator/models/obdh_basic.py` (`OBDHBasicModel`) | Worked examples on boot timing (H4b), watchdog behaviour, scrub (H3c), clock drift (H1), bus failover; HIL-style exercises in Ch 14 | 2, 4, 5, 6, 8, 9, 14 |
| On-board memory map and PUS S6 memory load/dump/check with access rules and live bindings | `smo-simulator/src/smo_simulator/memory_map.py`, config `configs/eosat1/memory/memory_map.yaml` | Ch 5 memory map and patching; Ch 14 memory-check verification against a CRC computed on the ground | 5, 14 |
| S15 on-board packet stores (capacity in packets, circular store) | `smo-simulator/src/smo_simulator/tm_storage.py`, `configs/eosat1/mcs/pus_services.yaml` | Store sizing (H5b), fill-rate problems | 5 |
| Failure injection catalogue: `watchdog_reset`, `obc_crash`, `memory_errors`, `memory_corruption`, `memory_segment_fail`, `clock_drift`, bus failures | `obdh_basic.py` `FailureSpec` entries; `smo_simulator/failure_catalog.py`, `failure_manager.py` | Fault-injection exercises; mapping hardware faults to observable telemetry | 8, 14 |
| Legacy threshold FDIR and fault-propagation model | `smo_simulator/fdir.py`; `configs/eosat1/subsystems/fdir.yaml`, `fdir/fault_propagation.yaml` | Hardware protection ladder (OBC 65 °C trip, reboot count > 4, CAN loss) | 8 |
| Thermal network (OBC node, heater, conductances) | `smo_simulator/models/thermal_network.py`, `tcs_basic.py` | Board temperature and time constant (H6a/H6b) feeding junction-temperature examples | 13 |
| EPS line model (unswitchable `obc` line, power-on reset) | `smo_simulator/models/eps_basic.py` | Power-on reset and latch-up power cycling | 4, 8 |
| PUS packet layer with CUC time header | `smo-common/src/smo_common/protocol/` | CUC encoding examples (H2) | 9 |
| MCS time correlation display | `smo-mcs` (time correlation, `tm_processor.py`) | Ground side of the clock budget | 9 |
| Failure-symptom generator | `sim/tools/failure_symptoms.py` | Tables of telemetry signatures per hardware fault for problems | 8, 14 |
| Power budget tool | `sim/tools/power_budget.py` | OBC share of orbit-average power (6 W line) | 2, 13 |

S6 changes nothing in `sim/`. Where the simulator is a training simplification (uniform SEU rate, fixed scrub decrement of 3 errors), the book says so and computes the engineering value with the tools below.

## 2. New C2O tools

### 2.1 `tools/seu-scrub/` — single-event upset rate and EDAC/scrub reliability

**Shared with D3** (*Space Environment*: spectra and dose–depth) **and D4** (*Product Assurance and Reliability*: Markov reliability). Proposed owner S6, with D3 supplying environment input files; editor to confirm (open question Q5).

- **Purpose.** Turn a device's measured SEE response and an orbit's particle environment into an upset rate, then turn the upset rate, the memory organisation, the code and the scrub period into an uncorrectable-error rate and a mission probability of failure.
- **Inputs (YAML).** Device: heavy-ion Weibull parameters (onset LET, width, shape, saturation cross section per bit), proton Weibull or Bendel parameters, sensitive-volume depth; memory: words, data bits, check bits, correction capability, interleaving; scrub period; environment: integral LET spectrum and proton spectrum behind a given shielding (imported from a SPENVIS/CREME-format file); mission duration.
- **Method.** (1) Heavy-ion rate by integrating the Weibull cross-section curve against the differential LET spectrum (rectangular-parallelepiped chord method in the extended version; simple σ(LET)·flux integral in the base version). (2) Proton rate by integrating the proton cross section against the proton spectrum. (3) Orbit-averaged and SAA-resolved rates. (4) Memory reliability: closed-form Poisson word-failure probability per scrub interval and a continuous-time Markov chain for SEC-DED with periodic scrubbing; Monte Carlo cross-check. (5) Outputs to `NUMBERS.md`-ready JSON.
- **Validation benchmarks (open, citable).** (a) The worked SEE-rate and dose examples in ECSS-E-HB-10-12A [ECSS-E-HB-10-12A] (to be confirmed clause by clause during build); (b) SPENVIS runs for a stated orbit and shielding [SPENVIS], archived with their input files so that the comparison is reproducible; (c) the closed-form/Monte Carlo agreement already shown in `analysis/00_baseline_check.py` H3d (Poisson P(≥2) vs simulation within 0.1 %); (d) the GR712RC heavy-ion saturation cross section of [Sturesson-2011] as a device input whose measured on-ground error counts can be reproduced.
- **Chapters.** 7, 8, 11 (configuration-memory upsets), Appendix C.

### 2.2 `tools/obc-budget/` — CPU, memory, bus-load and clock-error budgets

- **Purpose.** One place to compute the OBC resource budgets the design reviews ask for: CPU load against capacity, RAM and non-volatile memory allocation, packet-store fill and endurance, CAN/I²C/SpaceWire bus load, and the time-error budget from oscillator to time tag.
- **Inputs (YAML).** Reads EOSAT-1 files directly where they exist (`subsystems/obdh.yaml`, `memory_map.yaml`, `mcs/pus_services.yaml`, `telemetry/hk_structures.yaml`) plus a small S6 file for extension values (E1, E6, E7): processor DMIPS/MHz, bus bit rates, frame overheads, oscillator stability, GPS PPS accuracy.
- **Method.** CPU: task demand vs capacity with margin policy. Memory: region allocation, overlap and fill checks (as H5). CAN: frame bit count including worst-case bit stuffing for standard and extended identifiers, bus load per HK structure and rate; I²C/SPI throughput with overheads. Clock: drift × time since sync + correlation error + quantisation (CUC fine LSB).
- **Validation benchmarks.** CAN worst-case frame lengths against the frame format in [ECSS-E-ST-50-15C] and the Bosch CAN 2.0 specification (once a public copy is verified, SOURCES §9), checked by enumerating stuffing on bit strings; I²C timing against [NXP-UM10204] mode limits; memory checks against the configuration test `sim/tests/test_content/test_sim_consistency.py` named in `memory_map.yaml`; clock against H1 (independent stepping of the simulator's rule).
- **Chapters.** 3, 5, 6, 9, Appendix C.

### 2.3 `tools/fpga-lab/` — open-toolchain HDL examples with fault injection

- **Purpose.** A reproducible laboratory for Chapters 10–12 and 14: small, flight-relevant HDL blocks taken from the EOSAT-1 OBC, built and verified with open tools only.
- **Contents.** HDL sources (VHDL and Verilog versions where practical): hardware watchdog with windowed kick; TMR voter and a TMR-wrapped counter; SEC-DED (39,32) encoder/decoder; CRC-16 checker for telecommands; memory scrubber engine; CAN bit-timing/sample-point counter; a minimal NOEL-V or LEON3 GRLIB system for the iCE40/ECP5 class where it fits, else a simulation-only target.
- **Inputs.** Makefile targets and a YAML file per design (top module, target device, clock constraint, testbench, fault-injection plan).
- **Method.** Simulation with GHDL (VHDL) and Verilator (Verilog) driven by cocotb testbenches; synthesis with Yosys (`synth_ice40`), place and route with nextpnr, bitstream with IceStorm; formal checks with SymbiYosys (voter never outputs a minority value; watchdog bites within the window). Fault injection: flip register bits at random cycles in simulation and count detected/corrected/failed outcomes; resource overhead of TMR from Yosys `stat`.
- **Validation benchmarks.** (a) Known-answer tests: Hamming SEC-DED syndromes against an exhaustive software model derived from [Hamming-1950]; CRC-16 against the check value of the polynomial defined in the PUS/CCSDS standards (clause to be cited when verified); (b) formal proofs reproducible by anyone with SymbiYosys; (c) resource and Fmax reports compared with the quality-of-results method of [Shah-2019] on the same open flow; (d) TMR overhead compared with the factor-of-three-plus-voter estimate in [ECSS-E-HB-20-40A].
- **Chapters.** 8, 10, 11, 12, 14, Appendix C.

## 3. Tools S6 consumes but does not build

| Tool | Owner (proposed) | Use in S6 |
|---|---|---|
| Dose–depth and particle spectra for 513 km, 97.39° | D3 (*Space Environment*), possibly inside `tools/seu-scrub/` | E4, H7, Ch 7 |
| Parts-count reliability and derating checker | D4 (*Product Assurance and Reliability*) | Ch 13 reliability of the OBC board |
| Thermal network of the avionics stack | S2 (*Spacecraft Thermal Control*) | Board temperature boundary condition for junction temperatures, Ch 13 |
| Flight-software timing and partitioning analysis | S7 (*Flight Software*) | CPU demand per task feeding `obc-budget` |

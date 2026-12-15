# S7 — Tools

What the volume needs from software tools: the simulator capabilities it already uses (no change to `sim/`
is made by this volume), and the new C2O tools it proposes under `tools/<name>/` (MIT licence, README, CLI, YAML
inputs, tests that reproduce published benchmarks; brief §8). `tools/TOOL_MAP.md` does not exist yet and
`tools/` holds only `LICENSE`, so no tool below is known to be owned by another volume; the overlaps to check
are noted per tool.

## 1. Existing simulator capabilities used

| Capability | Module(s) | What the volume does with it | Chapters |
|---|---|---|---|
| Space packet and PUS-C header build/parse, CUC time, CRC-16 | `sim/packages/smo-common/src/smo_common/protocol/ecss_packet.py` | Reference implementation that students read alongside CCSDS 133.0-B-2; source of the H1 second route (`TMBuilder`) | 5, 6, 7 |
| PUS service definitions | `smo_common/protocol/pus_services.py`; `configs/eosat1/mcs/pus_services.yaml` | Service and subtype tables; capacities (S11 256, S12 64, S18 16×32, S19 32) | 6, 8, 10 |
| HK packet building | `smo_common/telemetry/tm_builder.py` | Packet sizes, the on-board time rule ("no untimestamped path") | 6, 7 |
| On-board service dispatcher | `sim/packages/smo-simulator/src/smo_simulator/service_dispatch.py` | The executable model of the OBSW's TC acceptance, S1 reporting, S6 MEM_LOAD/DUMP/CHECK, gating | 6, 11 |
| OBCP engine | `smo_simulator/obcp.py`; `configs/eosat1/obcp/*.yaml`; `sim/docs/OBCP_GUIDE.md` | Linear timed OBCPs; students write and load a new OBCP | 8 |
| FDIR and fault propagation | `smo_simulator/fdir.py`; `configs/eosat1/fdir/`; `monitoring/s12_definitions.yaml`, `s19_rules.yaml`; `monitoring_loader.py` | S12/S19 chains, phase gating, safe-mode sequence; SFMECA exercise | 8, 9 |
| OBDH model | `smo_simulator/models/obdh_basic.py`; `subsystems/obdh.yaml` | Boot loader/application states, watchdog, clock drift and GPS discipline, SEU counter, scrub | 4, 7, 9, 10 |
| Memory map | `smo_simulator/memory_map.py`; `configs/eosat1/memory/memory_map.yaml` | Writable/read-only regions, live-bound region (AOCS gains), S6 limits | 10, 11 |
| Packet stores | `smo_simulator/tm_storage.py`; `smo_common/dump_store.py` | S15 circular/linear stores; H2 | 10 |
| CCSDS link layers | `sim/packages/smo-rfsim/src/smo_rfsim/ccsds/` (`asm.py`, `scrambler.py`, `reed_solomon.py`, `convolutional.py`, `viterbi.py`, `bch.py`, `tc_cltu.py`, `tm_frame.py`, `virtual_channel.py`, `frame_sync.py`, `interleaver.py`) | Golden reference models for the HDL designs of Ch. 12–13 (cocotb compares HDL output with these) | 5, 12, 13 |
| TM/TC database export | `sim/tools/generate_xtce.py` → `configs/eosat1/xtce/eosat1.xml`; `sim/tools/generate_smdl.py` → `configs/eosat1/smdl/` | Database as the single source for flight and ground; SMP model export | 6, 15 |
| Test suite | `sim/tests/` (358 `test_*.py` files: `test_simulator/`, `test_integration/`, `test_content/`, `test_acceptance/` …) | Worked example of unit, integration and acceptance layers; regression on every change | 15 |
| MCS and TC/TM ports | `smo-mcs`, `smo-gateway`, `mission.yaml` `network.tc_port 8001 / tm_port 8002` | The ground end of SIL tests; how an external FSW or test driver connects | 15, App. E |

## 2. New C2O tools proposed

### 2.1 `tools/linkbudget-fsw/` — on-board data and uplink budget calculator (name to agree with S8)

- **Purpose.** Compute packet, frame and CLTU overheads; HK generation and channel rates; store endurance;
  uplink time for memory loads and files (H1, H2, H4).
- **Inputs.** YAML pointing at `hk_structures.yaml`, `ttc.yaml`, `rfsim.yaml`, `memory_map.yaml`,
  `pus_services.yaml`; overrides for what-if cases (OCF on/off, SDLS header/trailer, CFDP PDU size).
- **Method.** Octet-exact accounting per CCSDS 133.0-B-2, 132.0-B-3, 232.0-B-4, 231.0-B-4, 131.0-B-5 (the
  equations of Ch. 5); generalises `analysis/00_baseline_check.py`.
- **Validation benchmark (open, citable).** (a) CLTU structure: 8-octet BCH codeblock with 7 information
  octets, 2-octet start and 8-octet tail sequences (CCSDS 231.0-B-4); (b) TC frame header 5 octets, maximum 1024
  (CCSDS 232.0-B-4 §4.1); (c) RS(255,223) code rate 223/255 (CCSDS 131.0-B-5); (d) cross-check against the
  simulator's `TMBuilder` and `tc_cltu.py` output lengths (octet-for-octet).
- **Chapters.** 5, 6, 10, 11, 16. **Overlap.** S8 *Spacecraft Communications* and O2 may want the same
  overhead model for link budgets; offer it as shared or merge.

### 2.2 `tools/rtsched/` — real-time schedulability analysis

- **Purpose.** Utilisation tests, exact response-time analysis with blocking (priority ceiling/inheritance),
  and a discrete-event simulator of fixed-priority scheduling for teaching.
- **Inputs.** YAML task set (period, WCET, deadline, priority, resources); E-3 is the default.
- **Method.** Rate-monotonic utilisation bound n(2^{1/n} − 1); iterative response-time equation; event
  simulation over the hyperperiod.
- **Validation benchmark.** (a) the bound's limit ln 2 = 0.693 as n → ∞ (closed form); (b) agreement of
  analytical response times with the simulated worst case over the hyperperiod for every test set; (c) the
  Mars Pathfinder priority-inversion scenario (PATHFINDER) reproduced qualitatively: with inheritance off the
  high-priority task misses its deadline, with inheritance on it meets it. No closed benchmark data are used.
- **Chapters.** 3, 4, 9. **Overlap.** None known.

### 2.3 `tools/hdlkit/` — VHDL reference designs with open-tool verification

- **Purpose.** The FPGA functions of extension E-1 as small, readable VHDL-2008 designs (Verilog twins for
  two of them), each with a cocotb testbench, a formal property file and a GHDL/Yosys build.
- **Designs.** CRC-16-CCITT; CCSDS pseudo-randomiser; ASM inserter and frame synchroniser; RS(255,223)
  encoder; BCH(63,56) encoder and decoder with CLTU start-sequence search; TM frame generator with VC
  multiplexing; watchdog/reconfiguration FSM.
- **Inputs.** Generics in YAML (frame length 1115, SCID 1, VC IDs 0/1/7 from `rfsim.yaml`).
- **Method.** Simulation with GHDL (GHDL) driven by cocotb (COCOTB); formal checks with SymbiYosys (SBY);
  lint with Verilator for the Verilog twins (VERILATOR).
- **Validation benchmark.** (a) The CCSDS-defined constants: the ASM pattern and the randomiser sequence
  (CCSDS 131.0-B-5), the CLTU structure (CCSDS 231.0-B-4); (b) bit-exact agreement with the simulator's
  `smo_rfsim.ccsds` Python implementations on random and edge-case inputs; (c) the CRC-16 check value of the
  CRC used by `ecss_packet.crc16_ccitt` (CRC-16/CCITT-FALSE) on the standard nine-octet test string.
- **Chapters.** 12, 13, App. C. **Overlap.** S6 *On-board Computers and FPGAs* may plan FPGA examples: agree that
  S6 owns device and board, S7 owns HDL and verification (Q1).

### 2.4 `tools/fswlab/` — software-in-the-loop harness between open frameworks and the simulator

- **Purpose.** Run an F Prime or cFS deployment on a Linux host (later in an emulator) as the on-board
  software of a reduced EOSAT-1, with the simulator providing sensors, actuators and the ground segment.
- **Inputs.** YAML mapping between framework commands/telemetry channels and EOSAT-1 PUS services and
  parameter IDs (generated from `xtce/eosat1.xml`).
- **Method.** A thin bridge that speaks the simulator's TC/TM TCP framing (`smo_common.protocol.framing`) on
  one side and the framework's ground interface on the other; a scripted test runner reuses the simulator's
  procedure files as test cases.
- **Validation benchmark.** (a) The framework's own reference applications and tests (cFS sample app; F Prime
  Ref deployment and tutorials, FPRIME-UM); (b) a set of simulator acceptance tests (`sim/tests/test_acceptance/`)
  re-run with the bridge in the loop must pass unchanged.
- **Chapters.** 4, 6, 15, App. E. **Overlap.** V1 *Assembly, Integration and Test* (HIL and EGSE): agree that S7
  owns SIL, V1 owns HIL with flight hardware.
- **Unit stubs (added 2026-12-15).** For purchased units the subsystem side of the bridge is a set of simulator
  stubs generated from unit protocol descriptions (Ch. 4 §4.8, Ch. 15 §15.6.5). The descriptions, the unit-class
  interfaces and the transaction patterns would be read from the GenCube core (`gencube.core`, protocol record
  `gencube.protocol/1`) when it is installed; the bridge, the PUS mapping and the test runner stay this tool's own.
  `fswlab` must keep working without GenCube: EOSAT-1's generic units need no stubs.

### 2.5 Analysis scripts in this volume (not tools)

`analysis/00_baseline_check.py` (done); `03_rta.py` (E-3 task set); `05_link_overheads.py`; `07_clock_budget.py`
(drift, correlation error, light time); `08_obcp_timing.py`; `09_fdir_latency.py` (detection-to-safe time from
S12 repetition, tick and OBCP delays); `10_edac_scrub.py` (double-upset probability, store endurance);
`11_patch_uplink.py` (passes needed with real pass statistics); `13_tmr_reliability.py`; `15_coverage_example.py`
(MC/DC test set for an FDIR decision); `16_sdls_overhead.py`.

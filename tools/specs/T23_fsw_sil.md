# T23 `fsw_sil`: flight software in the loop with the EOSAT-1 simulator

Specification in the structure of a `tools/TOOL_MAP.md` §3 entry. Written 2026-12-04. P1 is built
at `tools/fsw_sil/` (README lists what is not yet built). Sources checked on 2026-12-04 are marked
**V**; identifiers not confirmed in this pass are marked **C**.

## 1. Volumes and chapters

- **Owner: S7** *Flight Software*: Ch. 4 (frameworks, the PUS-to-framework mapping of WE 4.2),
  Ch. 5 (space link: packet octets), Ch. 6 (PUS core services), Ch. 9 (FDIR), Ch. 15 (V&V:
  §15.6 software-in-the-loop, WE15.3), Appendix E Labs 3 and 6. S7 `TOOLS.md` §2.4 proposed this
  tool under the name `fswlab`; T23 is that tool.
- **Also used by:** S6 (the OBC that the flight software runs on; P3 processor-in-the-loop),
  V1 (the flatsat and HIL configuration of the AIT campaign; S7 and V1 agreed that S7 owns SIL and
  V1 owns HIL with flight hardware), O1 (the operations cards are the test cases; O1 Ch. 3 PUS
  services), D2 (verification evidence for software requirements).
- **Neighbours:** T16 `ait_kit` (card parser and criteria grammar, reused; its `run` automation
  drives the MCS, T23 drives the spacecraft side), T18 `fsw_kit` (analysis helpers: the dictionary
  diff and PUS coverage it computes become inputs to T23 P2), SpaceCDF (R1 X4: generation of F′
  projects; T23 runs what SpaceCDF generates).

## 2. Purpose

Run real flight software against the EOSAT-1 simulator as software-in-the-loop, with a path to
processor- and hardware-in-the-loop. The simulator provides the environment, the equipment
models, the link and the ground segment; the external on-board software (OBSW) runs the PUS
services and FDIR; the MCS commands it unchanged. The same operations cards that validate the
simulator's own on-board model become the test cases for the flight software (S7 §15.6.3), and a
run against the simulator's own model is the reference (WE15.3).

## 3. What the simulator does today (read for this spec, no code imported)

| Item | Where | Fact that matters here |
|---|---|---|
| Ports | `smo_simulator/server.py`, `mission.yaml network` | TC on TCP 8001, TM on TCP 8002 (fixed in `main()`), instructor HTTP on 8080 (`--port`), bind address `--host` / `SMO_BIND` |
| Framing | `smo_common/protocol/framing.py` | u16 length + packet; escape 0xFFFF + VCID + u16 length for VC1-7 (S15 playback on VC1) |
| Packets | `ecss_packet.py`, `tm_builder.py` | TC sec. header 3 octets `0x20 svc sub`; TM sec. header 9 octets `0x10 svc sub` + CUC 4+2 (J2000); CRC-16/IBM-3740 |
| On-board model | `engine.py` `_drain_tc_queue` → `_dispatch_tc` → `service_dispatch.py` | uplink gate (`uplink_active`), bootloader subset, bus and power gates, S1.1 → S1.3 → dispatch → S1.7/S1.8, COMMAND_REJECTED 0x030B, deferred completions |
| HK | `engine._emit_hk_packets`, `hk_structures.yaml` | per-SID timers in sim time, power and bus gates, SID 1 EPS 105 octets every 1 s |
| Events and FDIR | `_emit_event`, `fdir.py`, `monitoring/*.yaml` | S5 subtype = severity 1-4; S12 monitors and S19 actions run inside the engine |
| TM path | `_enqueue_tm` | downlink gate (`downlink_active`: PA on, line hot, station or override), rate pacing, S15 stores |
| MCS | `smo_mcs/server.py` | `--connect host:TM`, `--tc-port`, `--sim-state-url`; commands with `POST /api/pus-command`; keeps its own TC sequence count |
| smo-link | `smo-link` | proves that a process can stand in for the simulator's three ports (the GSG does it on the ground host) |

The on-board model is in the engine, behind the TC queue and in front of `_enqueue_tm`. That is
where an external OBSW has to sit.

## 4. Interface design

### 4.1 Boundary

| Direction | Carries | P1 transport without patch ("proxy") | Patched transport ("replace", `sim_patch/`) |
|---|---|---|---|
| Ground → OBSW | telecommands | the OBSW's own TC port (the MCS is pointed at it with `--tc-port`) | the simulator's TC port; every TC that passes the uplink gate is sent on the bus (`tc`) |
| OBSW → ground | telemetry | the OBSW's own TM port (`--connect`) | bus `tm` → `_enqueue_tm` (downlink gate, VC0, S15 stores apply) |
| Environment → OBSW | sensor values, on-board time | the simulator's HK packets for the SIDs the OBSW owns, decoded with the database (quantised by the HK scaling, only while the downlink is up) | bus `sensors` every tick: every parameter as float, OBT from the OBC clock |
| OBSW → environment | actuator commands | S8.1 / S20.3 telecommands on the simulator's TC port, sequence counts 0x3F00-0x3FFF, their S1 reports consumed | bus `actuate` → `dispatcher.dispatch()` without S1, `ack` back |
| OBSW → simulator's model | telecommands the OBSW does not own | passed on unchanged to the simulator's TC port | bus `dispatch` → `_dispatch_tc` |

The OBSW owns a declared set: telecommands (`Obsw.owns`: S17 all; S3.5/6/27/31 for its SIDs;
S5.5/6 for its events; S20.1/3 for its parameters), HK SIDs, event IDs and settable parameters.
The simulator withholds its own copies of what the OBSW owns (proxy: the OBSW drops them and logs
them as `shadow`; replace: the bridge suppresses the SIDs and events) and keeps everything else.
Services move from the simulator's model to the flight software one at a time, which is how a
real OBSW is integrated.

### 4.2 Bus protocol `c2o.fsw_sil.bus/1`

Newline-delimited JSON over one TCP connection; the simulator listens (`--obsw-bus-port`), the
OBSW connects. Messages (`bus.py` docstring is normative):

```
sim -> obsw  {"type":"hello","schema":"c2o.fsw_sil.bus/1","speed":4.0,"obt":849312000.5,"sim":{...}}
             {"type":"sensors","obt":849312001.0,"tick":12,"params":{"256":32.7,...}}
             {"type":"tc","hex":"1801c00100042011017a41"}
             {"type":"ack","ref":"a16128","ok":true,"reason":""}
obsw -> sim  {"type":"hello","schema":"c2o.fsw_sil.bus/1","obsw":"...","suppress":{"sids":[1],"events":[[257,257],...]}}
             {"type":"tm","hex":"..."}  {"type":"dispatch","hex":"..."}
             {"type":"actuate","ref":"a16128","service":8,"subtype":1,"data_hex":"1406"}
```

JSON lines keep the bridge small, language-neutral (an F′ or cFS adapter, a C stand-in or a
Renode peripheral model can all speak it) and readable in a log. When no OBSW is connected the
patched simulator behaves exactly as today.

### 4.3 Time, determinism, observability (S7 §15.6.2)

- **Time.** OBT comes from the simulator: the CUC of the sensor HK (proxy) or the OBC clock in
  every `sensors` message (replace). Between frames the OBSW interpolates with the simulator speed.
  The OBSW core takes OBT as an argument on every call, so it is deterministic and can be stepped
  (P2: a `step` message for lock-step runs faster than real time).
- **Determinism.** The OBSW core has no clock, random number or I/O of its own; a run is
  repeatable given the same sensor frames and telecommands (the standalone mode replays frames).
- **Observability.** Every packet in and out, every forwarded or withheld packet, every
  actuation and its S1 result is a JSON line in the OBSW log; the harness keeps it with the result.

### 4.4 Path to processor- and hardware-in-the-loop

The bus is the seam. PIL (P3): the flight binary runs in an emulator (Renode, MIT, Cortex-M /
RISC-V / SPARC; LEON3 support not confirmed) whose UART or CAN peripheral is bridged to the bus
by a small adapter; the harness and the cards do not change. HIL (V1): the engineering-model OBC on
the flatsat talks CAN to a bus-to-CAN gateway that the simulator's models drive, and the MCS
commands it through the RF EGSE. Timing on the target, drivers, EDAC, the boot chain and the
FPGA stay out of reach of SIL (S7 §15.6.5).

## 5. Inputs and outputs

**Inputs.** The EOSAT-1 configuration (`sim/configs/eosat1/`: `hk_structures.yaml`,
`parameters.yaml`, `event_catalog.yaml`, `tc_catalog.yaml`, `s12_definitions.yaml`, the
operations cards in `procedures/`), read through `c2o_core.eosat1`; YAML cases below; the
simulator source tree to run (default the checkout's `sim/`, `$C2O_FSW_SIL_SIM_ROOT` for a
patched copy).

**Outputs.** Test results (Markdown / JSON / YAML) with per-step S1 sequences, telemetry checks,
events and actuations; the OBSW packet log; the reference comparison table (WE15.3); the PUS
compatibility table; NUMBERS rows (packet sizes, rates, overheads: calculated; latencies:
estimated); exit status 1 on a failed check.

### 5.1 Case schemas

| Schema | Keys |
|---|---|
| `c2o.fsw_sil.obsw/1` | `name`, `apid`, `profile` (`eosat1`, `pus-c`), `subsystem`, `hk [{sid, enabled, interval}]`, `events {owned: [id or "lo-hi"]}`, `parameters {settable: [{id, min, max, initial}]}`, `monitors [{param, low, high, event, repetition, name, source}]`, `actions [{on_event, tc, args, reason}]`, `internal_seq {start}`, `sensor_sids`, `source`, `note` |
| `c2o.fsw_sil.sil_test/1` | `title`, `obsw`, `mode` (`proxy`, `replace`, `reference`), `sim {speed, warmup_s, setup [instructor commands]}`, `card`, `card_steps`, `grammar`, `approx_tolerance`, `steps [{name, tc, args, raw_hex, instructor, wait_s, timeout_s, expect {verification, reports, events, no_events, verify [{param, op, value, within_s}], actuated}}]`, `compare_with_reference`, `compare_exclude`, `checks {max_failed_steps}`, `expected` |
| `c2o.fsw_sil.budget/1` | `title`, `sids`, `profiles`, `tier_bps`, `tier_name`, `checks {max_fraction_of_tier}`, `expected` |
| `c2o.fsw_sil.compat/1` | `title`, `vectors [{name, build {tc/args or kind tc/tm/hk/s1 ...} or parse_hex, profile, expect_hex, expect_len, expect, expect_problems}]`, `spacepackets`, `findings` |

## 6. Method

1. **Codec.** CCSDS 133.0-B-2 primary header; PUS secondary header in two profiles (`eosat1` as
   flown, `pus-c` per ECSS-E-ST-70-41C 7.4.3.1 / 7.4.4.1); CRC-16 per ECSS-E-70-41A Annex A.1;
   CUC 4+2 from J2000; the port framing with the VC escape. Written from the documents, not
   from the simulator's code.
2. **OBSW core** (`obsw.py`): verification in the simulator's order (S1.1, S1.3, service reports,
   S1.7, or S1.2 / S1.8 with the failure notice and event 0x030B); HK on OBT; event enable and
   disable per event ID; S20 report and range-checked set of declared parameters; S12-style
   monitors with a repetition count raising S5 events; S19-style actions sent to the equipment.
3. **Runtime** (`runtime.py`): the OBSW as a separate process in `proxy`, `replace` or
   `standalone` mode, routing by `Obsw.owns`, all I/O logged.
4. **Harness** (`harness.py`, `siltest.py`): the simulator as a separate GPL process on its own
   loopback address (127.x.y.z, so its fixed ports never collide), set up through its instructor
   API; the OBSW process; a ground client that frames and numbers telecommands as the MCS does.
   Steps come from a card (T16 `ait_kit` parsers: `**TC:**` lines encoded from the catalogue,
   `**Verify:**` lines converted to telemetry checks with the MCS meaning "true at least once
   within N s") and from the case. A check passes on the S1 subtypes, reports, events, telemetry
   and actuations it names.
5. **Reference comparison** (WE15.3): the same case with `mode: reference` (simulator alone);
   per step, the S1 subtypes and the outcome of every checked parameter are compared; sequence
   counts and times are excluded by construction.
6. **PUS compatibility**: published vectors in both profiles, octet equality with the simulator's
   own builders (run in a separate process in the tests), checks of captured simulator TM,
   spacepackets as an independent PUS-C codec, and probe cases that pin observed behaviour of the
   simulator's model to findings PUS-07 to PUS-10.

## 7. External tools: open tools surveyed and used

| Tool | Licence (status) | What it is | Use in T23 |
|---|---|---|---|
| **F Prime (F′)**, NASA JPL | Apache-2.0 (V, github.com/nasa/fprime) | component/port framework, FPP models, generated dictionary, Python GDS; v4.4.2 is the latest release on GitHub (V); `Svc.Ccsds` SpacePacketFramer/Deframer, TmFramer, TcDeframer exist in v4 (V) | **chosen framework** (below); P2 builds an EOSAT-1 deployment; `fprime-tools` 4.4.0 on PyPI (V) |
| **NASA cFS** (cFE, OSAL, PSP, apps) | Apache-2.0 (V, github.com/nasa/cFS) | software bus framework; v7.0.1 (V); pc-linux and RTEMS targets | the alternative: the bus protocol is framework-neutral, a cFS CI/TO adapter is P3 |
| **Basilisk**, AVS Lab | ISC (V) | astrodynamics simulation with flight-software algorithm modules | not used: EOSAT-1's environment is the simulator; possible P3 dynamics cross-check |
| **42**, NASA GSFC | licence not stated on the repository page; NOSA to confirm (C) | dynamics simulator with socket IPC to other applications (V) | not used; not imported (licence unconfirmed) |
| **OpenSatKit** | cFS + COSMOS + 42 kit (V); kit licence not stated (C) | teaching distribution | reference for the cFS route only |
| **spacepackets** (Python) | Apache-2.0 (V, PyPI 0.32.0) | CCSDS and PUS-A/PUS-C packet library | **used** (optional extra `compat`): independent PUS-C codec and header/CRC reader in the tests; it reads EOSAT-1 TM as PUS-A (finding PUS-01) |
| fastcrc (dependency of spacepackets) | MIT (package metadata) | CRC library | indirectly, through spacepackets |
| **Renode**, Antmicro | MIT (V) | multi-node embedded emulator: Cortex-A/R/M, RISC-V, SPARC (V); LEON3 not named | P3 processor-in-the-loop candidate |
| **QEMU** | GPL-2.0 (C) | machine emulator; has a LEON3 board model (source file `hw/sparc/leon3.c`, C) | P3 alternative, run only as an external program (Principle 8) |
| EOSAT-1 simulator and MCS | GPL-3.0 | the environment, equipment models and ground segment | run as separate processes; spoken to over TCP and HTTP; never imported |
| T16 `ait_kit` (C2O) | MIT | card and criteria parsers | imported (optional; card steps need it) |

**Choice of F′ for P1, with reasons.** (1) R1 already chose F′ as the flight-software
generation target and SpaceCDF will generate F′ projects (R1 X4); one framework from design to
operations. (2) S7's WE15.3 specifies an F′ deployment as the SIL flight software. (3) F′ v4 ships
CCSDS Space Packet framer and deframer components, so the ground link needs only the EOSAT-1 PUS
secondary header and an S1 component, not a new transport. (4) Its component-and-port model puts
device access behind typed ports, which is the sensor/actuator boundary of §4.1. (5) Apache-2.0.
cFS maps more PUS services fully (S7 Table 4.2: 8 full against F′'s 6) and has the RTEMS/LEON3
heritage, so it stays the documented alternative. **P1 runs a thin Python stand-in** instead of a
built F′ deployment: an F′ build needs the C++ toolchain, `fprime-bootstrap` and a clone of the
framework at build time, which cannot be part of an offline test suite. The stand-in implements
exactly the pieces S7 WE 4.2 says a PUS mission must write on top of F′ (the S1 layer, the PUS
framing of HK, events and parameters, the FDIR monitors), behind the same bus, so P2 replaces it
without touching the harness, the cards or the simulator side.

## 8. Validation benchmarks

| Benchmark | Value | Status |
|---|---|---|
| ECSS-E-70-41A Annex A.1.5 CRC verification data (4 sequences) | 1D0F, CC9C, 04A2, 7FD5 | V |
| CRC catalogue (Cook), CRC-16/IBM-3740 check over "123456789" | 0x29B1 | V |
| spacepackets documentation: PUS-C ping TC[17,1] and reply TM[17,2] octets | CRC 0x161D, 0x86D7 (all octets) | V |
| S7 NUMBERS 5-1: EOSAT-1 TC[17,1] | 11 octets, CRC 0x7A41 | consistency |
| S7 NUMBERS 5-27: SID 11 beacon dump | 29 octets, CRC 0x3D15 | consistency |
| S7 NUMBERS: SID 1 packet and rate; boot-set HK | 105 octets, 840 bit/s; 847.7 bit/s | consistency |

Independent routes in the tests: CRC by `binascii.crc_hqx`; packet octets by the simulator's own
builders in a separate process; PUS-C octets by spacepackets; HK packing by a hand `struct` route;
packet sizes by captured simulator TM; S1 sequences by the reference run of the simulator's model.
Latencies have no benchmark and are labelled "engineering estimate".

## 9. EOSAT-1 examples (`tools/fsw_sil/examples/eosat1/`)

| File | Shows | Result (2026-12-04) |
|---|---|---|
| `obsw_eps.yaml` | the EPS slice: SID 1, 52 reportable parameters, 1 settable, 4 monitors from `s12_definitions.yaml`, 1 action | ownership table |
| `sil_com001_eps_checkout.yaml` | COM-001 steps 1, 2, 7 from the card plus S17, S3, S5, S20, FDIR and a corrupted TC | 18/18 steps pass in proxy mode and in replace mode (patched copy) |
| `sil_we15_3_compare.yaml` | WE15.3 at P1 scale | 8/8 steps identical to the simulator's own model |
| `sil_pus_probes.yaml` | findings PUS-07 to PUS-10 on the simulator's model | 8/8 probe steps reproduce the findings |
| `budget_eps_hk.yaml` | boot-set HK 847.7 bit/s (84.8 % of SAFE) vs 880.8 bit/s with PUS-C headers | consistent with S7 H1b |
| `compat_eosat1_pus.yaml` | vectors, spacepackets cross-check, findings PUS-01 to PUS-11 | 8 vectors, all agree |

## 10. Scope and priority

- **P1 (built).** Interface design and bus protocol; codec in two profiles; minimal external OBSW
  (PUS 1, 3, 5, 17, 20; EPS HK; EPS FDIR); OBSW process in proxy, replace and standalone modes;
  SIL harness with card-driven steps and reference comparison; PUS compatibility tests and
  findings; the simulator patch for replace mode (`sim_patch/`, proposed, tested on a copy).
- **P2.** An F′ deployment (FPP components: PUS deframer/router, S1 verification with deferred
  completion, HK packetizer for the EOSAT-1 SIDs, EventManager mapping, PrmDb for S20, a monitor
  component) built for Linux and run in place of the stand-in; dictionary generated from the
  EOSAT-1 database (with T18); lock-step time (`step` message); the MCS process itself as the
  ground in the harness (`POST /api/pus-command`, `/api/verification-log`); the `sim/tests/
  test_acceptance` cases re-run with the OBSW in the loop (S7's main validation benchmark);
  more services (S9, S11, S12/S19 as services, S15).
- **P3.** Processor-in-the-loop in Renode (or QEMU LEON3 as an external program) with a
  peripheral-to-bus adapter; a cFS route (CI/TO adapter); bus-to-CAN gateway for the V1 flatsat;
  fault injection on the bus (dropped frames, latency, bit flips).

## 11. Effort and priority

M for P1 (delivered), L for P2, M for P3. Priority: P2 overall in TOOL_MAP terms (S7 is not a
priority volume), but the PUS compatibility findings PUS-01, PUS-07 and PUS-08 should reach the
simulator maintainers now, because they affect every volume that quotes EOSAT-1 packets.

## 12. What `sim/` and `c2o_core` would need

- **sim/** (`tools/fsw_sil/sim_patch/`): the OBSW bridge (new module, about 160 lines) with hooks
  in `_drain_tc_queue`, after the TC drain in the tick, `_emit_hk_packets` and `_emit_event`;
  `--tc-port`, `--tm-port`, `--obsw-bus-port` on the server. Separately, the defects behind
  PUS-07 to PUS-10 and the TM PUS version octet (PUS-01).
- **c2o_core:** nothing required. Useful additions: a long-running variant of
  `external.run_external` (start, wait for readiness, stop) for GPL services, and a shared
  "simulator process" helper that T16 `run` and T23 could both use.

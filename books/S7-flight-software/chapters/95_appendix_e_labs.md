# Appendix E — Laboratory Exercises with F Prime and cFS

Six laboratory exercises take the methods of the book onto a workstation. They use two open flight-software frameworks, NASA JPL's F Prime and NASA Goddard's core Flight System (cFS), and the open EOSAT-1 simulator. Each lab states its aim, what it needs, the steps, what to hand in and how it is assessed. Labs 1 and 2 can be done with either framework; Labs 3 to 6 assume the framework chosen in Lab 1. All run on a Linux host (a virtual machine is adequate); none needs flight hardware.

The labs are written against the frameworks' own documentation [FPRIME-UM; CFS; CFS-TRAIN] and the simulator as it stands in this edition. Framework commands change between releases, so each lab names the step and the documentation section that defines it, and gives the command as it was at the time of writing. Where a step needs the C2O tool `fswlab`, which is planned but not yet built (Appendix C), the lab has students build the minimal part of it themselves.

**Table E.1** — The laboratory exercises.

| Lab | Title | Chapters | Typical duration |
|---|---|---|---|
| 1 | Build and run a framework | 4 | 3 h |
| 2 | A PUS-like housekeeping component | 4, 6 | 4 h |
| 3 | Connect a framework to the simulator | 5, 15 | 6 h |
| 4 | An S12-style monitor with MC/DC tests | 8, 15 | 4 h |
| 5 | Load and verify a patch | 10, 11 | 3 h |
| 6 | A software-in-the-loop regression | 15 | 4 h |

---

## Lab 1 — Build and run a framework

**Aim.** Build a framework's reference deployment on the host, run it, send it a command and see its telemetry, and relate what you see to Chapter 4's description of components, ports, the software bus and rate groups.

**Needs.** A Linux host with a C/C++ compiler, CMake, Python 3 and Git.

**Steps, cFS.** Follow the build instructions in the cFS bundle repository [CFS]. At the time of writing they are: clone the bundle with its submodules; copy the sample makefile and the sample mission definitions into the top level; then

```
make SIMULATION=native prep
make
make install
cd build/exe/cpu1
./core-cpu1
```

The core starts, loads the applications listed in its start-up script and prints their initialisation events. The cFS training module walks through the same steps and the role of each application [CFS-TRAIN].

**Steps, F Prime.** Follow the installation and tutorial sections of the F Prime user manual [FPRIME-UM]. At the time of writing a new project is created with the `fprime-bootstrap` tool, the project's virtual environment activated, and the reference deployment generated and built with `fprime-util generate` and `fprime-util build`; the ground data system is started with `fprime-gds`, which opens a browser interface listing commands, events and channels.

**Tasks.**
1. List the applications (cFS) or components (F Prime) running and, for five of them, the EOSAT-1 PUS service they correspond to, using Chapter 4's mapping table.
2. Send a no-operation command and find its acknowledgement and event.
3. For F Prime, find the rate groups in the topology and their periods; for cFS, find the scheduler table. Compare with EOSAT-1's 0.5 s, 1 s and 10 s rate groups (extension E-3, Chapter 3).

**Hand in.** The mapping table of task 1, a screenshot of the command and its acknowledgement, and a half-page comparison for task 3.

**Assessment.** Correct mapping (40 %), evidence of a working build and command (30 %), comparison (30 %).

---

## Lab 2 — A PUS-like housekeeping component

**Aim.** Write a component that collects five parameters at a commanded interval and emits them as one packet, with enable, disable and one-shot report commands, and test it.

**Needs.** Lab 1; Chapter 6 §6.3.

**Steps.**
1. Specify the component from EOSAT-1's housekeeping service: structure identifier, collection interval, enable and disable (TC[3,5], TC[3,6]), one-shot report (TC[3,27]); packing with scale factors and saturation at the field's range.
2. In F Prime, define the component in FPP with a rate-group input port, telemetry channels or a packet output, and commands; in cFS, write an application that subscribes to a scheduler message and publishes a telemetry message on the software bus.
3. Implement packing with saturation. Include the case that Chapter 14 (WE14.1) found in the simulator: a non-finite input must not be packed as zero. Choose and document your rule.
4. Write unit tests: interval timing, enable/disable, one-shot report, saturation high and low, non-finite input.

**Hand in.** Source, unit tests with their results, and a one-page specification with the packing rule.

**Assessment.** Specification and packing rule (30 %), tests including the non-finite case (40 %), working component (30 %).

---

## Lab 3 — Connect a framework to the simulator

**Aim.** Build a minimal bridge so that the simulator's mission control system can send a telecommand to the framework and display its telemetry, which is the core of the `fswlab` harness of Chapter 15.

**Needs.** Labs 1 and 2; the EOSAT-1 simulator started with `./start.sh` from `sim/`; Chapter 5 §5.2 and Appendix B.

**Steps.**
1. Read `smo_common/protocol/framing.py`: TM and TC travel over TCP as packets with a 2-octet big-endian length prefix, with an escape for records on virtual channels other than 0. The simulator's TC and TM ports are set in `mission.yaml` (`network.tc_port` 8001, `tm_port` 8002).
2. Write a bridge in Python that (a) reads TC packets from the ground side, decodes the primary and secondary headers with `smo_common.protocol.ecss_packet.decommutate_packet`, and translates TC[17,1] and the three housekeeping commands of Lab 2 into framework commands; (b) takes the framework's telemetry and builds EOSAT-1 TM packets with `build_tm_packet`, including TM[1,1] and TM[1,7] verification reports and TM[17,2].
3. Run the simulator's MCS against the bridge instead of the simulator's own on-board model, send TC[17,1] and see TM[1,1], TM[1,7] and TM[17,2] in the console.
4. Add the housekeeping packet of Lab 2 as a new SID and display it.

**Hand in.** The bridge source, a log of the round trip with timestamps, and a list of every field you had to translate and where its definition lives (database, catalogue or framework dictionary).

**Assessment.** Working round trip (40 %), housekeeping display (20 %), translation list and its sources (40 %). The translation list is the start of the generated mapping file that `fswlab` will produce from the XTCE database.

---

## Lab 4 — An S12-style monitor with MC/DC tests

**Aim.** Implement on-board limit monitoring with repetition counts and a validity condition, and test it to MC/DC.

**Needs.** Lab 2; Chapter 8 §8.2 and Chapter 15 §15.3.

**Steps.**
1. Implement a monitor component with a table of definitions (parameter, low limit, high limit, repetition count, validity parameter, enabled flag) that runs once per second, keeps a counter per definition and emits an event on each transition into and out of violation.
2. Write the decision as Chapter 15 does, $D = E \wedge V \wedge (L \vee H) \wedge C$, in a single function with no other logic.
3. Write the six tests of Table 15.2 and run them with a coverage tool (gcov for C or C++, `coverage.py` for Python) with branch coverage enabled. Then delete one test and see which condition loses its independence pair.
4. Add the definition of EOSAT-1's bus-voltage check (alarm below 27.7 V) and the attitude-error check with its validity parameter `aocs.pointing_limits_valid` from `monitoring/s12_definitions.yaml`.

**Hand in.** Source, tests, the coverage report, and a paragraph on what the deleted test revealed.

**Assessment.** Correct transitions and repetition behaviour (30 %), MC/DC set and coverage report (40 %), EOSAT-1 definitions (30 %).

---

## Lab 5 — Load and verify a patch

**Aim.** Carry out the upload chain of Chapter 11 on the simulator: load a region with service 6, verify it by checksum and dump, and see the effect.

**Needs.** The simulator and its MCS; `memory/memory_map.yaml`; Chapter 10 §10.5 and Chapter 11 §11.3.

**Steps.**
1. From `memory_map.yaml`, find the AOCS gain region (12 octets, three float32 values) and its address, and the transfer limits (`max_load_bytes`, `max_check_bytes`, `max_dump_bytes`).
2. Compute the CRC-16/CCITT-FALSE of the three new gains you will load, on the ground, with `ecss_packet.crc16_ccitt`.
3. Send TC[6,2] MEM_LOAD with the catalogue's field layout (memory identifier, address, data), then TC[6,9] MEM_CHECK over the region, and compare the reported CRC with yours. Dump the region with TC[6,5] and compare octet by octet.
4. Observe the attitude response in the AOCS telemetry with the new gains, then restore the original gains and verify again.
5. Try three refused loads: to the boot PROM, to an unmapped address, and one octet longer than the load limit. Record each failure code and failure notice and look them up in Appendix A.

**Hand in.** The command log, the CRC comparison, the before-and-after attitude plots and the three refusals with their codes.

**Assessment.** Correct load and verification (40 %), effect observed and reverted (30 %), refusals explained (30 %).

---

## Lab 6 — A software-in-the-loop regression

**Aim.** Run one of the simulator's acceptance tests twice, once with the simulator's own on-board model and once with the framework through the bridge of Lab 3, and compare the results: the test of Chapter 15 WE15.3 at laboratory scale.

**Needs.** Labs 3 and 4; `sim/tests/test_acceptance/`.

**Steps.**
1. Choose an acceptance test that uses only services your framework implements (for most groups: the connection test and housekeeping enable, disable and report).
2. Run it against the simulator as shipped and record the verification reports and the telemetry fields it checks.
3. Run it with the bridge in place of the on-board model, with the same seed and scenario.
4. Compare the two runs field by field. Declare in advance, in a file, the fields that may differ (packet sequence counts, for example) and the reason; any other difference is a failure.
5. Introduce a deliberate defect in your housekeeping component (an off-by-one in the interval) and show that the regression catches it.

**Hand in.** The two logs, the declared-differences file, the comparison result, and the evidence that the deliberate defect was caught.

**Assessment.** Both runs and the comparison (40 %), declared differences justified (30 %), defect caught (30 %).

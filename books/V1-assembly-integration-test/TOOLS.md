# V1 — Tools

What *Assembly, Integration and Test* needs from software. Part A lists capabilities that already exist in the open
simulator and mission control system (`sim/`) and how the book uses them as EGSE and test software. Part B proposes
new C2O tools under `tools/<name>/` (MIT, YAML inputs, CLI, tests reproducing published cases, per the drafting brief
§8). `tools/TOOL_MAP.md` does not exist yet; `tools/` holds only `LICENSE`, so no other volume has claimed these
tools. The test-level tool is shared with S1 and S2 and needs the editor's ruling on ownership (PLAN.md Q8).

---

## A. Existing `sim/` capabilities used as EGSE and test software

The book's thesis for Chapter 7 is that the software an operations team flies with should be the software the AIT
team tests with, so that the database, procedures and displays are validated on the flight spacecraft before launch
(ECSS-E-ST-70 system validation tests; ECSS-E-ST-70-32 one language for test and operations). The simulator suite
already speaks CCSDS/PUS over real sockets, which is what makes that reuse possible.

| Capability | Module(s) | EGSE role in V1 | Chapters |
|---|---|---|---|
| Telecommand encoding, catalogue and verification | `smo_common/commanding/{catalog,encode,decode}.py`, `smo_mcs/tc_manager.py`, `configs/eosat1/commands/tc_catalog.yaml` (220 commands) | Check-out terminal: sends TC[s,st] to the spacecraft over the umbilical or RF SCOE and verifies S1 acknowledgements | 7, 8 |
| Telemetry decommutation, limits, archive | `smo_mcs/tm_processor.py`, `smo_mcs/tm_archive.py`, `smo_common/telemetry/*`, `telemetry/parameters.yaml` (458 parameters), `hk_structures.yaml`, `mcs/limits.yaml` | Real-time monitoring and limit checking during every test; archive is the raw test record | 7–12 |
| Automated procedure execution | `smo_mcs/procedure_runner.py` (command, wait, tlm_check, go_nogo, branch steps; pause/skip/insert), `smo_common/procedures/schema.py`, `docs/PROCEDURE_SCHEMA.md` | Runs functional test sequences step by step with pass/fail per step; the same engine flies the operations cards | 7, 8, 13 |
| Procedure static audit | `sim/tools/procedure_audit.py` | Checks that every TC and TM a test procedure names exists and is reachable before a TRR | 7, 14 |
| Packet protocol and framing | `smo_common/protocol/{ecss_packet,pus_services,framing}.py`; `smo-rfsim` (CCSDS framing, Reed–Solomon, BPSK/QPSK, channel impairments) | Umbilical and RF SCOE emulation; bit-error and frame-sync tests in the RF compatibility chapter | 7, 13 |
| Link to remote hardware or station | `smo-link` (`agent.py`, `gateway.py`, `channel.py`) | Connects the MCS to a spacecraft or station that is not on the same LAN: the pattern for a remote test site and for the end-to-end test through a real ground station | 7, 13 |
| Fault injection | `smo_simulator/failure_manager.py`, `failure_catalog.py`, `scenarios/*.yaml` | FDIR test cases on the software validation facility before they are repeated (where safe) on the FlatSat | 8 |
| Database export | `sim/tools/generate_xtce.py` (CCSDS 660.0-B-2 XTCE), `generate_smdl.py` | Moves the flight database into another EGSE (for example Yamcs) so the database, not the tool, is the controlled item | 7 |
| Between-pass / test-run report | `sim/tools/tm_report.py`, `smo_common/reporting/*` | Draft test-report data: packet counts, event log, HK trends, 3σ step and cadence-gap flags | 7, 14 |
| Power and link budgets | `sim/tools/power_budget.py`, `sim/tools/link_budget_ladder.py` | Expected values for the power-on and RF compatibility tests | 8, 13 |
| Operations procedures | `configs/eosat1/procedures/` (73 procedures: 7 LEOP, 13 commissioning, 14 nominal, 3 EOL, 30 contingency, 6 emergency) | Source of functional tests: the commissioning checkouts become the system functional test; LEOP cards are rehearsed in the end-to-end test | 8, 13, 15 |
| Thermal network | `smo_simulator/models/thermal_network.py`, `tcs.yaml` | Pre-test prediction of plateau times and heater duty in TVAC | 10 |
| Instructor recorder and truth | `smo_simulator/instructor/{recorder,truth}.py` | Replays a test run for the anomaly investigation exercise | 14 |

**What V1 asks of the simulator owner (requests, not changes made by V1):**
1. An AIT limit set selectable at start-up (V1-X15).
2. A "hardware-in-the-loop" connection profile in `smo-link` so the MCS can command a FlatSat or the PFM over a
   serial/umbilical bridge with the same database.
3. A test-report export from `procedure_runner` (per-step result, timestamps, operator, configuration hash) in a form
   that matches the ECSS-E-ST-10-03 test report DRD fields.

## B. New C2O tools

### B1. `tools/testlevels/` — test-level derivation (shared with S1 and S2)

- **Purpose.** Derive and check environmental test levels and their margins: random vibration PSDs and their grms,
  dB operations and envelopes, sine profiles (sweep time, displacement/acceleration crossover), quasi-static test
  factors, SDOF response by Miles' equation, thermal test temperatures from predicted ranges and margins, cycle and
  duration budgets.
- **Inputs (YAML).** A launch environment file (MPE break points, sine MPE, QS factors, source and date), a standard
  file (GEVS, ECSS-E-ST-10-03, LSP-317, or a provider's table: factors, durations, cycles), a unit list with predicted
  temperature ranges and ratings, and the test article (mass, first mode, Q).
- **Method.** Exact log-log integration of piecewise ASDs; envelopes on a dense log grid; Miles' equation
  √(π/2 · f_n · Q · ASD(f_n)); a_sine = (2πf)² d; margins per ECSS-E-ST-31 Fig. 3-1 or GEVS Table 2.2-2; cycle
  duration t = 2ΔT/Ṫ + 2(t_dwell + t_test). The functions in `analysis/00_baseline_check.py` are the prototype.
- **Validation benchmarks (open, citable).** GEVS Table 2.4-4 overall 6.8 grms; GEVS Table 2.4-3 overall 14.1 and
  10.0 grms; SPX-RPUG Table 4-6 overall 5.57 grms; GEVS Table 2.6-1 cycle counts reproduced from the rule table;
  D1 Ch. 14 worked values (6.78 / 9.59 grms; 4.98 Hz crossover at 1.25 g, 12.5 mm). All five pass in the baseline
  script today (NUMBERS.md H1, H2).
- **Chapters.** 3, 9, 10, Appendix A. S1 uses the vibration functions, S2 the thermal margins.

### B2. `tools/vcd/` — verification control document and test-matrix tracker

- **Purpose.** Keep the verification control document (ECSS-E-ST-10-02 Annex B) for EOSAT-1 as data: every
  requirement with method(s), level, stage, model, responsible, test or analysis reference, status and close-out
  evidence; report coverage (requirements with no method, tests with no requirement, methods not closed at a review).
- **Inputs (YAML).** Requirements (ID, text, parent), verification records, test list, model list.
- **Method.** Join and validate; produce the VCD table, a test × requirement matrix, a close-out summary per review
  (TRR, QR, AR) and a burn-down by date; export Markdown and CSV for the book.
- **Validation benchmark.** Reproduce the D1 Ch. 14 UniSat-1 verification matrix (10 requirements, Table in §14.5)
  and check every column the ECSS-E-ST-10-02 Annex B DRD requires is present; unit tests for each coverage rule.
- **Chapters.** 2, 4, 14, Appendix B.

### B3. (Optional) `tools/aitplan/` — integration sequence and campaign schedule

- **Purpose.** Turn the integration tree and test list into a precedence network, compute the critical path and
  float, and draw the AIT flow and Gantt figures.
- **Inputs (YAML).** Activities with durations, predecessors, facility and model.
- **Method.** Critical-path method (forward/backward pass).
- **Validation benchmark.** To be chosen: an open CPM worked example (for example from NASA's schedule-management
  handbook, to be verified before use).
- **Chapters.** 4, 15. Could instead be a function of B2 if the editor prefers fewer tools.

No new EGSE tool is proposed: the EGSE is the simulator's MCS (Part A).

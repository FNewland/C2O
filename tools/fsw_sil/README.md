# c2o_fsw_sil

Tool T23 (`tools/specs/T23_fsw_sil.md`): flight software in the loop with the EOSAT-1
simulator, for volume S7 (*Flight Software*, Ch. 4, 6, 9, 15 and Appendix E; S7 `TOOLS.md` calls
it `fswlab`), also used by S6, V1 and O1. MIT licence (`tools/LICENSE`). This is the P1 scope:
the interface design, a minimal external on-board software (OBSW), the SIL harness and the PUS
compatibility tests.

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`) and `pyyaml`.
Optional: `spacepackets` (Apache-2.0, extra `compat`; tested with 0.32.0) for the independent
PUS-C cross-checks, `c2o-ait_kit` (`tools/ait_kit`, found in the checkout) to read the
operations cards. Running against the simulator needs its own dependencies (`aiohttp`, `numpy`,
`pyyaml`); tests that need the simulator skip when it cannot start.

```
pip install -e tools/c2o_core -e "tools/fsw_sil[compat]"   # add --break-system-packages if needed
pytest tools/fsw_sil/tests                                  # also runs without installing
c2o-fsw_sil validate --report md                            # validation appendix table
c2o-fsw_sil validate --document > tools/fsw_sil/VALIDATION.md
```

## The idea in one paragraph

The simulator models the on-board software itself: the engine accepts telecommands, emits the
S1 reports, packs HK and runs FDIR. T23 lets a separate process take that job over, one service
at a time. The external OBSW declares what it owns (here: S17, S3 for the EPS SID 1, S5 for its
FDIR events, S20 for the EPS parameters); it executes those telecommands, reports that HK and
raises those events, and hands everything else to the simulator's own model. The simulator keeps
the environment, the equipment models, the link and the ground ports; the MCS commands the
spacecraft as before. The operations cards are the test cases, and the same steps run against the
simulator's own model are the reference (S7 WE15.3).

## Two ways to put the OBSW in the loop

| Mode | Needs | Ground connects to | Sensors and actuators | Limitations |
|---|---|---|---|---|
| `proxy` | nothing (runs today) | the OBSW's TC/TM ports (MCS: `--connect 127.0.0.1:<tm> --tc-port <tc> --sim-state-url http://<sim>/api/state`) | the simulator's HK of the owned SIDs as sensor data; S8.1/S20.3 telecommands to the simulator, sequence counts 0x3F00-0x3FFF, their S1 reports consumed | L1 sensor values quantised by the HK scaling and only while the simulated downlink is up; L2 the OBSW's TM bypasses the downlink gate; L3 owned TCs bypass the uplink gate; L4 two TM source sequence counters on APID 1; L5 the simulator's own load shedding and S12/S19 still act on the EPS |
| `replace` | `sim_patch/` applied to a copy of `sim/` | the simulator's ports, unchanged | bus `c2o.fsw_sil.bus/1`: full-precision parameters and OBT every tick, `actuate` messages | L4 and L5 remain (patch follow-ups) |
| `standalone` | nothing | the OBSW's ports | sensor frames replayed from a file | no environment; for PUS tests of the OBSW alone |

Everything the OBSW withholds from the simulator (its HK, its events) is logged as `shadow`, every
packet in and out as one JSON line. The harness deletes the process directories (simulator log,
OBSW log) after a run unless `$C2O_FSW_SIL_KEEP` is set.

## What it does

| Area | Module | Content |
|---|---|---|
| Packets | `packets` | CCSDS space packets with a PUS secondary header in two profiles: `eosat1` (as flown: TM header `0x10 svc sub CUC6`, TC header `0x20 svc sub`) and `pus-c` (ECSS-E-ST-70-41C: version 2, counter, destination and source IDs); CRC-16/IBM-3740; CUC 4+2 from J2000 |
| Framing | `framing` | u16 length records with the 0xFFFF VC escape of the simulator's ports |
| Services | `services` | S1 (with the failure notice), S3.25, S5, S17, S20 data fields |
| Database | `database` | HK structures, parameters, events, TC catalogue and S12 limits read through `c2o_core.eosat1`; HK pack with saturation, unpack; TC argument encoding from the catalogue |
| OBSW | `obsw` | `Obsw`: S1 in the simulator's order, HK on OBT, event enable/disable per ID, S20 report and range-checked set, S12-style monitors with repetition, S19-style actions; `owns()` is the routing rule. No I/O, OBT passed in, deterministic |
| SIL I/O | `bus` | proxy-mode HK sensor decoder; the bus protocol of the patch |
| Process | `runtime` | `c2o-fsw_sil obsw --mode proxy|replace|standalone` |
| Harness | `harness`, `siltest` | simulator and OBSW as separate processes (each simulator on its own 127.x.y.z address); MCS-like ground client; steps from cards (via T16 `ait_kit`) and cases; expectations on S1 sequences, reports, events, telemetry, actuations; reference comparison |
| Compatibility | `compat` | findings PUS-01 to PUS-11 (EOSAT-1 dialect and simulator behaviour against PUS-C), packet checks, spacepackets cross-check |
| Cases and CLI | `cases`, `cli` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

## Command line

```
c2o-fsw_sil ownership --input examples/eosat1/obsw_eps.yaml
c2o-fsw_sil budget    --input examples/eosat1/budget_eps_hk.yaml [--out DIR]
c2o-fsw_sil compat    --input examples/eosat1/compat_eosat1_pus.yaml
c2o-fsw_sil sil       --input examples/eosat1/sil_com001_eps_checkout.yaml [--mode proxy|replace|reference]
c2o-fsw_sil sil       --input examples/eosat1/sil_we15_3_compare.yaml        # WE15.3: SIL vs reference
c2o-fsw_sil sil       --input examples/eosat1/sil_pus_probes.yaml            # findings PUS-07..10
c2o-fsw_sil obsw      --config examples/eosat1/obsw_eps.yaml --mode proxy --sim-host 127.0.0.1 \
                      --ground-tc-port 8201 --ground-tm-port 8202 --log obsw.jsonl
c2o-fsw_sil encode    --tc HK_REQUEST --arg sid=1 --seq 1
c2o-fsw_sil decode    --hex "18 01 C0 01 00 04 20 11 01 7A 41"
c2o-fsw_sil card      --card commissioning/eps_checkout.md --steps 1,2,7
c2o-fsw_sil findings  [--class deviation|defect|doc|info] [--lang fr]
c2o-fsw_sil run       --input <any case>
c2o-fsw_sil validate  [--report md|json|yaml] [--document]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot` (accepted; no figures).
Exit status 1 when a check fails (a step, a vector, a budget limit, an expected value, a
benchmark); 2 when the simulator cannot be started for a `sil` case. `sil --mode replace` runs the
simulator tree named by `$C2O_FSW_SIL_SIM_ROOT` (a patched copy).

### Case files

| Schema | Keys |
|---|---|
| `c2o.fsw_sil.obsw/1` | `name`, `apid`, `profile`, `subsystem`, `hk [{sid, enabled, interval}]`, `events {owned}`, `parameters {settable [{id, min, max, initial}]}`, `monitors [{param, low, high, event, repetition, name, source}]`, `actions [{on_event, tc, args, reason}]`, `internal_seq {start}`, `sensor_sids` |
| `c2o.fsw_sil.sil_test/1` | `title`, `obsw`, `mode`, `sim {speed, warmup_s, setup}`, `card`, `card_steps`, `grammar`, `approx_tolerance`, `steps [{name, tc, args, raw_hex, instructor, wait_s, timeout_s, expect {verification, reports, events, no_events, verify, actuated}}]`, `compare_with_reference`, `compare_exclude`, `checks {max_failed_steps}`, `expected` |
| `c2o.fsw_sil.budget/1` | `title`, `sids`, `profiles`, `tier_bps`, `tier_name`, `checks {max_fraction_of_tier}`, `expected` |
| `c2o.fsw_sil.compat/1` | `title`, `vectors [{name, build or parse_hex, profile, expect_hex, expect_len, expect, expect_problems}]`, `spacepackets`, `findings` |

Times inside a SIL case (`within_s`, `timeout_s`, `wait_s`) are simulator seconds; the harness
divides by the case speed and adds 3 s of wall-clock margin for the simulator's 1 Hz tick.

## How S7, V1 and O1 use it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "fsw_sil" / "src"))
from c2o_fsw_sil import build_tc, load_database
from c2o_fsw_sil.cases import run_case
build_tc(1, 17, 1, seq=1).hex()                                   # S7 5-1
res = run_case(".../tools/fsw_sil/examples/eosat1/budget_eps_hk.yaml")     # S7 H1b and the PUS-C cost
```

* **S7 Ch. 4 and 6:** findings PUS-01 to PUS-06 (`c2o-fsw_sil findings`) for the PUS chapter; the
  stand-in's modules show what WE 4.2 says a PUS mission writes on top of a framework (the S1
  layer, HK packing, event mapping, parameter store).
* **S7 Ch. 15 WE15.3 and Appendix E Labs 3 and 6:** `sil_we15_3_compare.yaml` is the worked
  example run at P1 scale; Lab 3's bridge is `runtime.py` in proxy mode.
* **S7 Ch. 9:** the EPS monitors and actions of `obsw_eps.yaml` and the FDIR step of the COM-001
  case.
* **V1:** the same cases run against the flatsat later (P3); the SIL logs are test evidence for
  T16 reports.
* **O1:** the cards are executable; findings PUS-07 and PUS-08 change what an operator can expect
  from TC(5,6) and from a corrupted telecommand.

## Licence boundary

No module imports `sim/` code (a test parses every import). The simulator and its MCS are run as
separate programs (`python -B -m smo_simulator.server`, bytecode writing off, so nothing is written
into `sim/`) and spoken to over TCP and HTTP. The configuration is read as data through
`c2o_core.eosat1`. The tests run the simulator's packet builders in a separate Python process
(`c2o_core.external.run_external`, `python -I -B`) as the second route for packet octets. The patch
in `sim_patch/` is GPL-3.0 like the files it changes and is not applied to the checkout.

## Validation

`VALIDATION.md` (written by `c2o-fsw_sil validate --document`): 12 benchmark files (ECSS-E-70-41A
CRC vectors, the CRC catalogue check value, the spacepackets PUS-C examples, S7 NUMBERS), the
independent-route checks, the EOSAT-1 numbers reproduced, the SIL runs and the compatibility
findings. Latencies are engineering estimates.

## Not yet built

* **An F′ deployment** in place of the Python stand-in (P2). F′ is the chosen framework (spec §7);
  building it needs the C++ toolchain and `fprime-bootstrap` at build time, so it cannot be part of
  the offline tests. `fprime-tools` was not installed for P1.
* **The real MCS as the ground in the harness** (`POST /api/pus-command`, reading
  `/api/verification-log`). P1's ground client frames and numbers telecommands as the MCS does; the
  MCS needs only `--connect`, `--tc-port` and `--sim-state-url` to point at the OBSW in proxy mode,
  but that run is not automated or tested yet.
* **`sim/tests/test_acceptance` with the OBSW in the loop** (S7's main validation benchmark): those
  tests drive the engine in-process, so they cannot run against an external process without a
  network-level port of the tests.
* **Lock-step time** (a `step` message so the simulator waits for the OBSW); runs are paced by the
  simulator's real-time tick.
* **Services beyond 1, 3, 5, 17, 20 and subsystems beyond EPS**; S3.1/S3.3 (custom SIDs) stay with
  the simulator.
* **Limitations L1-L5** of the modes table. L5 matters for FDIR tests: in a low-SoC case the
  simulator's own load shedding also switches lines, so the COM-001 FDIR step checks that the
  OBSW's shed command completed, not the line's end state.
* **Processor-in-the-loop** (Renode, or QEMU's LEON3 model as an external program) and the V1
  flatsat bus-to-CAN gateway (P3).
* **French case text.** Messages, findings, check marks and table headings are in both catalogues
  (`--lang fr`); titles, step names and check details written in the case files and in `cases.py`
  stay in English.

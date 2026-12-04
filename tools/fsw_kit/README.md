# c2o_fsw_kit

Tool T18 of `tools/TOOL_MAP.md`: analysis helpers for flight software, owned by volume S7
(*Flight Software*). It answers three questions about an on-board software design:

1. Will the tasks meet their deadlines? (rate-monotonic tests, exact response-time analysis,
   blocking, priority inversion)
2. Do two TM/TC dictionaries describe the same commands and telemetry? (EOSAT-1 YAML, XTCE,
   F Prime JSON)
3. Which PUS-C services, subservices and message types does the mission use? (coverage against
   ECSS-E-ST-70-41C)

It does not generate F Prime projects (SpaceCDF does, R1 X4) and does not run flight software
against the simulator (that is T23 `fsw_sil`, which imports this package). MIT licence
(`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`) and `pyyaml`;
`matplotlib` only for `--plot`. No network at run time.

```
pip install -e tools/c2o_core -e tools/fsw_kit       # add --break-system-packages if needed
pytest tools/fsw_kit/tests                           # also runs without installing
c2o-fsw_kit validate --report md                     # validation appendix table
c2o-fsw_kit validate --document > tools/fsw_kit/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/fsw_kit/src` on `sys.path`; the
package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method | Status |
|---|---|---|---|
| Utilisation tests | `utilisation`, `ll_bound`, `utilisation_tests` | Liu and Layland bound n(2^(1/n) - 1), hyperbolic bound prod(U_i + 1) <= 2, harmonic sets U <= 1 | benchmarked |
| Response times | `rta` | R = C + B + sum ceil(R/T_j) C_j over higher priorities, iterated from C + B; exact rational time; deadlines up to the period; RM, DM or given priorities | benchmarked |
| Blocking | `blocking_terms`, `CriticalSection` | priority ceiling (one section of a lower task on a resource whose ceiling reaches the task) and priority inheritance (Sha, Rajkumar and Lehoczky bound) | PCP benchmarked; PIP engineering estimate |
| Sensitivity | `breakdown_factor`, `max_wcet`, `scaled` | exact, over the scheduling points of Lehoczky, Sha and Ding | benchmarked (S7) |
| Simulation | `simulate` | event-driven pre-emptive fixed-priority schedule over the hyperperiod from a synchronous release; the second route for every response time | second route |
| Priority inversion | `Job`, `simulate_jobs`, `compare` | exact event-driven simulation of jobs sharing mutexes under no protocol, priority inheritance and the immediate priority ceiling | benchmarked (S7) |
| Watchdog | `watchdog_kick_interval`, `missed_kicks_tolerated` | T + R - BCET for a kick at the end of a periodic job | closed form |
| Dictionaries | `load_eosat1`, `load_xtce`, `load_fprime`, `diff`, `to_fprime`, `write_fprime` | one model (commands with typed arguments, telemetry, events); names matched by a map, then a rule; argument count/name/type, id and type differences | benchmarked |
| PUS-C coverage | `coverage`, `load_standard` | the 318 message types of ECSS-E-ST-70-41C clause 8 with their clause 6 subservice, against `mcs/pus_services.yaml` and `commands/tc_catalog.yaml` | benchmarked (S7) |
| Cases and CLI | `cases.run_case`, `c2o-fsw_kit` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails | |

A method marked *engineering estimate* has no published numeric benchmark; its output carries that
label and it may not close a verification item (principle 6). See `VALIDATION.md` section 2.

### Conventions

* **Units.** Times are SI seconds at the API. Case files give times as strings with units
  (`"70 ms"`, `"0.5 s"`) or `{eosat1: ...}` references; a bare number for a time is refused. A
  task may give `rate` (a frequency) instead of `period`. Tables print milliseconds.
* **Exact time.** Inside `sched` and `inversion` every time is a `fractions.Fraction` (floats are
  rounded to 1 ns first), so a response that equals a multiple of a period is exact and
  `ceil(R/T)` never rounds the wrong way.
* **Priorities.** Larger is more urgent. `order: rm` (default) sorts by period, `dm` by deadline,
  `given` uses the `priority` of each task. Ties keep input order. In `inversion`, ties between
  equal effective priorities go to the higher base priority, as S7's `ch03_inversion.py` does.
* **Normalised types.** `u8 u16 u32 u64 i8 i16 i32 i64 f32 f64 bool var` (`var` is a variable
  length byte string or text) or `other:<name>`. EOSAT-1 telemetry types come from the first HK
  structure that packs the parameter (scaled integers), so an F Prime channel carrying the
  engineering value as `F32` shows as a type difference: a SIL bridge needs that calibration.
* **TM side of the coverage.** The configuration has no report catalogue. Reports are taken from
  HK structures (`TM[3,25]`), event severities (`TM[5,1..4]`), every `TM[s,n]` named in a
  telecommand description and any list the case declares (`tm_declared`). It is a lower bound.

## Command line

```
c2o-fsw_kit sched     --input examples/eosat1/eosat1_rate_groups.yaml [--out DIR] [--plot]
c2o-fsw_kit inversion --input examples/eosat1/s7_we3_3_inversion.yaml --plot --out DIR
c2o-fsw_kit dictdiff  --input examples/eosat1/eosat1_dictdiff_xtce.yaml
c2o-fsw_kit pus       --input examples/eosat1/eosat1_pus_coverage.yaml
c2o-fsw_kit run       --input <any case>                     # dispatch on the schema line
c2o-fsw_kit rta       --tasks "RG-A:500ms:70ms,RG-1:1s:120ms,RG-S:10s:300ms"
c2o-fsw_kit bound     --n 3
c2o-fsw_kit coverage  [--format json]
c2o-fsw_kit standard  [SERVICE]                              # ECSS-E-ST-70-41C message types
c2o-fsw_kit export-fprime --out eosat1_fprime_dictionary.json
c2o-fsw_kit validate  [--report md|json|yaml] [--document]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot` (Gantt charts for `sched`
and `inversion`; file names `fsw_kit_schedule[_fr].png`, `fsw_kit_inversion[_fr].png`, to be
renamed to the series pattern by the volume that uses them).

### Case files

| Schema | Keys |
|---|---|
| `c2o.fsw_kit.sched/1` | `tasks [{name, period or rate, wcet, deadline, priority, blocking, offset}]`, `order`, `critical_sections [{task, resource, length}]`, `protocol pcp/pip/none`, `simulate`, `breakdown`, `max_wcet [{task, keep}]`, `scale [{factor or target_utilisation}]`, `watchdog {task, bcet, timeout or timeout_ticks + tick_rate}`, `expect {response, utilisation, tolerance}`, `checks {schedulable}`, `extensions` |
| `c2o.fsw_kit.inversion/1` | `jobs [{name, priority, release, deadline, segments [[cpu, d] or [cs, mutex, d]]}]`, `protocols`, `expect {protocol: {job: time}}` |
| `c2o.fsw_kit.dictdiff/1` | `a`, `b` (`{kind: eosat1/xtce/fprime, path}`), `mapping` (a `c2o.fsw_kit.dictmap/1` file), `rule exact/xtce/fprime`, `sections`, `scope {mapped, services}`, `compare_ids`, `compare_types`, `compare_arg_names`, `expect`, `export_fprime` |
| `c2o.fsw_kit.dictmap/1` | `commands`, `telemetry`, `events`: maps from side-A names to side-B names |
| `c2o.fsw_kit.pus_coverage/1` | `standard`, `tm_declared [[s, n]]`, `expect` |

`examples/eosat1/s7_extensions.yaml` carries the S7 extension values the configuration does not
define (E-3 WCETs and the RG-S period, the WE3.2 BCET); the loader labels them `[EXTENSION]`.

## How S7 and T23 call it

From an `analysis/` script:

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "fsw_kit" / "src"))
from c2o_fsw_kit import Task, rta, simulate, breakdown_factor, max_wcet, Job, simulate_jobs
from c2o_fsw_kit import load_eosat1, load_xtce, load_fprime, diff, coverage

E3 = [Task("RG-A", 0.5, 0.070), Task("RG-1", 1.0, 0.120), Task("RG-S", 10.0, 0.300)]
[r.response for r in rta(E3)]                       # [0.07, 0.19, 0.49] s
d = diff(load_eosat1(), load_xtce(".../xtce/eosat1.xml"))   # WE6.3
cov = coverage()                                    # Appendix A Table A.1
```

* **S7 Ch. 3** (`ch03_rta.py`, `ch03_inversion.py`): `rta`, `simulate`, `breakdown_factor`,
  `max_wcet`, `scaled`, `watchdog_kick_interval`, `simulate_jobs` reproduce every number of
  NUMBERS.md Chapter 3 (`examples/eosat1/eosat1_rate_groups.yaml`, `s7_p3_1_four_tasks.yaml`,
  `s7_we3_3_inversion.yaml`).
* **S7 Ch. 6 WE6.3**: `eosat1_dictdiff_xtce.yaml`. **Ch. 1, Ch. 4, Appendix A**:
  `eosat1_pus_coverage.yaml`.
* **S7 Appendix C Table C.2**: `c2o-fsw_kit validate --report md` prints those rows and more.
* **T23 `fsw_sil`**: `load_fprime(<deployment dictionary>)`, a `c2o.fsw_kit.dictmap/1` file between
  EOSAT-1 mnemonics and F Prime commands and channels, and `diff(..., scope={"mapped": True})` give
  the bridge's command and channel table and its type differences;
  `examples/eosat1/fprime_eosat1_reduced.json` and `fprime_eosat1_map.yaml` show the shape (an
  illustrative, hand-written dictionary, not one F Prime generated).

## Licence boundary

No module imports `sim/` code (a test checks every import). EOSAT-1 configuration files, including
`xtce/eosat1.xml`, are read as data. S7's analysis scripts are not run (they write into `books/`);
the tests read their JSON outputs. `fprime-tools` (Apache-2.0) is not needed: the F Prime JSON
dictionary is read with the standard library.

## Not yet built

* Response-time analysis for deadlines beyond the period (busy-period analysis), release jitter,
  and non-pre-emptive sections. `rta` refuses D > T.
* Nested critical sections in `inversion` (a job holds at most the mutex of its current segment), so
  transitive inheritance chains do not arise; the stack resource policy is not modelled.
* The link and uplink budget part S7 Appendix C.1 assigns to T18 (`linkbudget-fsw`: packet, frame,
  CLTU and RS overheads, H1/H4 numbers). It is not in the TOOL_MAP spec of T18 and overlaps T14
  `sclink`; left for the editor to place.
* A report (TM) catalogue for EOSAT-1, which would make the TM side of the coverage complete; the
  standard's capability sets (which subtypes are minimum capability) are not yet in the data file.
* Event and parameter (F Prime `parameters`) comparison beyond names and ids; F Prime `records`,
  `containers` and `telemetryPacketSets` are read but not compared.
* `fprime-tools` cross-check of `to_fprime` output (optional extra; needs a network install).

## Validation

`VALIDATION.md` (generated by `c2o-fsw_kit validate --document`) lists the 36 benchmark cases,
the method status, the independent-route checks, the S7 numbers reproduced and the findings.

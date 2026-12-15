# c2o_dependability

Tool T13 of `tools/TOOL_MAP.md`: dependability analyses for volume D4 (*Product Assurance
and Reliability*) and the subsystem FMECA rows of the S-volumes. FMECA worksheet in the
ECSS-Q-ST-30-02C scheme, reliability block diagrams with the fault tree of the same structure,
parts-count prediction and part derating checks. MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only).

```
pip install -e tools/c2o_core -e tools/dependability     # add --break-system-packages if needed
pytest tools/dependability/tests                         # also runs without installing
c2o-dependability validate --report md                   # validation appendix table
c2o-dependability validate --write tools/dependability/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/dependability/src` on
`sys.path`; the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Life laws | `life.r_exp`, `r_weibull`, `r_lognormal`, `Life`, `weibull_median`, `weibull_mean`, `fit_to_lambda` | exponential, Weibull, lognormal; FIT = failures per 10^9 h; time in s inside |
| Redundancy | `r_k_of_n`, `r_k_of_n_general`, `r_cold_pair`, `r_standby_markov` | k of n (identical: binomial sum; non-identical: dynamic programming); cold standby with dormant ratio d and switching coverage c, closed form for a pair, exact Markov chain (matrix exponential) for 1 + n spares |
| RBD | `rbd.build`, `rbd.R`, `mttf`, `importance`, `monte_carlo`, `uncertainty`, `apply_variant` | tree of series / parallel / k_of_n / standby blocks, one-shots per unit, duty cycles, beta-factor common cause; MTTF as the integral of R; Birnbaum, improvement potential, criticality importance; seeded Monte Carlo of the same logic; R(t) quantiles under lognormal rate uncertainty (error factor); single-string evaluation; sensitivity variants |
| Fault trees | `fta.cut_sets`, `top_exact`, `rare_event`, `mcub`, `importance`, `from_rbd` | MOCUS with absorption (and, or, k-of-m vote gates); exact top event by Shannon decomposition on repeated events; rare-event and min-cut upper bound; Birnbaum, Fussell-Vesely (risk reduction and rare-event forms), RAW, RRW; the static tree of any RBD |
| FMECA | `fmeca.score_rows`, `pn_of`, `sn_of`, `ConfigIndex`, `process_critical` | P = 1 - exp(-alpha lambda T), one-shot or stated; PN from ECSS Table 5-2 (or a tailored scale), SN from Table 5-1, CN = SN x PN, critical items (clause 5.3a), SPF list; detection references checked against the EOSAT-1 configuration; RPN comparison and Spearman rank correlation; process FMECA (clauses 8.3-8.4) |
| Parts count | `partscount.parse_rows`, `summary` | lambda = sum N lambda_i prod(pi); every row cites its source; Pareto share by row and group |
| Derating | `derate.load_table`, `check_stress`, `minimum_rating`, `junction_limit_c` | stress ratio against the family's load ratio (constant or a temperature curve), minimum rating and next catalogue rating, Tj = T_ref + P theta against min(abs, Tjmax - margin, fraction Tjmax) |
| Cases and CLI | `cases.run_case`, `c2o-dependability` | YAML in, Markdown / JSON / YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

Every output lists the methods it used with their status: `benchmarked` when a benchmark in
`benchmarks/` covers the method, otherwise "engineering estimate", which may not close a
verification item (TOOL_MAP principle 6). All twelve methods are benchmarked (VALIDATION.md §2).

### The code holds no factor

Derating factors and the FMECA scheme numbers are data in `src/c2o_dependability/data/`,
each row with its clause and status, listed with SHA-256 in `data/MANIFEST.yaml`
(`c2o-dependability data` checks them):

| id | Document | File |
|---|---|---|
| `ecss-q-st-30-02c` | ECSS-Q-ST-30-02C (2009), Tables 5-1, 5-2, clauses 4.3a, 5.2n, 5.3a, 8.3-8.4 | `ecss_q_st_30_02c.yaml` |
| `eee-inst-002` | EEE-INST-002 (NASA/TP-2003-212242) with Addendum 1 (2008), Table 4 | `derating_eee_inst_002.yaml` |
| `ecss-q-st-30-11c-r2` | ECSS-Q-ST-30-11C Rev.2 (2021), Tables 6-1, 6-2, 6-19, 6-30, 6-36 | `derating_ecss_q_st_30_11c_r2.yaml` |

A user may pass the path of their own table in the same schema wherever an id is accepted.
Rows with status `C` are flagged `[TO CONFIRM]` in outputs. Failure rates are never shipped:
the RBD and FMECA read a rate table in the SpaceCDF format (`design/configs/reliability_rates.yaml`,
the C2O planning values, which that file marks unverified; the output says so), and the parts
count takes the user's rates with a source per row.

### Conventions

* **Units.** Time is SI seconds inside; case files give `"3 yr"`, `"26298 h"`, `"200.25 d"`
  (the year is the Julian year, 8766 h, as D4 uses) or `{eosat1: <file.yaml:key>}`. Failure
  rates are FIT (`fit:`), per 10^6 h (`lambda_per_1e6h:`) or an MTBF with a unit. Voltages,
  currents, powers and temperatures are strings with units (`"34 V"`, `"60 degC"`); a bare
  number is refused. Thermal resistance is written `"20 K/W"`.
* **One-shots in k-of-n.** Each unit must both deploy and survive: r1 = p R_life, then the
  k-of-n sum (D4's convention). SpaceCDF's Phase A model separates the two, which is optimistic
  when k < n (VALIDATION.md §5).
* **Static and dynamic fault trees.** The fault tree is static (cold spares become hot, a
  switching event carries 1 - c); the exact cold-standby value comes from the RBD of the same
  structure (`fault_tree: true` in an RBD case prints both).

## Command line

```
c2o-dependability rbd        --input examples/eosat1/eosat1_rbd_mission.yaml [--out DIR] [--plot] [--seed N]
c2o-dependability fta        --input examples/eosat1/eosat1_fta_command_link.yaml
c2o-dependability fmeca      --input examples/eosat1/eosat1_fmeca.yaml [--eosat1 PATH]
c2o-dependability partscount --input examples/eosat1/eosat1_partscount_tier2.yaml
c2o-dependability derate     --input examples/eosat1/eosat1_derating.yaml
c2o-dependability run        --input <any case>                  # dispatch on the schema line
c2o-dependability kofn       --r 0.98 --k 3 --n 4
c2o-dependability standby    --fit 1500 --time "3 yr" --dormant 0.1 [--n 3] [--coverage 0.95]
c2o-dependability successrun --R 0.98 --C 0.90
c2o-dependability tables     [eee-inst-002|ecss-q-st-30-11c-r2|ecss-q-st-30-02c]
c2o-dependability validate   [--report md|json|yaml] [--write VALIDATION.md]
c2o-dependability data
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR`
(writes `<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot` (R(t) curve,
FMECA criticality matrix), `--seed` (overrides the Monte Carlo seeds of an RBD case; the seed
used is recorded). Exit status 1 when a check fails: a reliability requirement, a Monte Carlo
check beyond 4 sigma, a missing detection reference, a stress ratio or junction temperature
over its limit, or an `expect:` value not reproduced. The EOSAT-1 derating example exits 1 on
purpose: the INA226-Q1 current monitor sees 0.944 of its rating against 0.80 (D4 Table 10.1).

### Case files

| Schema | Keys |
|---|---|
| `c2o.dependability.rbd/1` | `mission_time`, `times`, `rates`, `dormant_ratio`, `root` (blocks: `name`, `type` unit/series/parallel/k_of_n/standby, `blocks` or `n`, `k`, `unit`, `fit`, `mtbf`, `weibull {beta, eta}`, `lognormal {median, sigma}`, `R`, `one_shot`, `duty`, `beta`, `dormant_ratio`, `coverage`, `ef`, `source`), `single_string`, `requirement {R_min, at}`, `importance`, `monte_carlo {n, seed, max_sigma}`, `uncertainty {n, seed}`, `variants [{name, set, remove, add, times}]`, `fault_tree`, `curve {to, points}` |
| `c2o.dependability.fta/1` | `mission_time`, `rates`, `events {name: {q, fit, unit, mtbf, one_shot_failure, scale, source}}`, `gates {name: {type and/or/vote, inputs, k}}`, `top`, `importance`, `variants [{name, set, importance}]` |
| `c2o.dependability.fmeca/1` | `mission_time`, `rates`, `scheme`, `pn_scale`, `compare_scale`, `rows [{id, item, function, mode, cause, phase, local_effect, next_effect, end_effect, severity, probability {unit or fit + fraction, one_shot, one_shot_failure, given + basis, level}, detection [{fdir: [param, threshold]}, {s12: id}, {s19: id}, {prop: fault_id}, {ttc: key}, {ground: text}], compensation, spf}]`, `process_rows [{step, sn, pn, dn}]`, `rpn {severity, occurrence, detection, threshold, catastrophic_tiebreak}`, `eosat1_checks`, `checks {all_fdir_rules_cited, onboard_detection_for_severity}` |
| `c2o.dependability.partscount/1` | `mission_time`, `parts [{part, family, group, quantity, fit or lambda_per_1e6h or mtbf, pi {name: factor}, source}]`, `requirement {fit_max, R_min}` |
| `c2o.dependability.derate/1` | `standard`, `environment {name: {dim, value or max/min [..], unit}}`, `parts [{ref, family, standard, temperature {ambient or case}, rating {param}, applied {param or "@env"}, junction {t_ref, power, theta, tjmax}}]`, `select [{name, family, parameter, applied, temperature, series, standard}]` |

All schemas accept `title`, `note` and `expect: [{key, value, abs | rel, source}]`, which
turns a published or book value into a check.

## EOSAT-1 examples (`examples/eosat1/`)

| File | D4 numbers it reproduces |
|---|---|
| `eosat1_rbd_mission.yaml` | H1: R(3 y) 0.830295, R(1 y) 0.929808, single string 0.629318 / 0.839842; block table 3.5; gains 3.6; sensitivities 3.19, 3.24-3.27; D4-DR-06 coverage 0 (0.7834 / 0.9118) |
| `eosat1_rbd_obc_pair.yaml` | H2 / 3.7: 0.999167, limits 0.999242 and 0.998504; coverage 3.13-3.15 |
| `eosat1_rbd_wheels.yaml` | 3.12 and ch. 6: 3 of 4 at 1, 3, 5 y; beta 0.10 |
| `eosat1_rbd_command_link.yaml` | ch. 6: dynamic 2.508503e-3, static 4.497212e-3, Table 6.2 grid, hidden single points |
| `eosat1_fta_command_link.yaml` | ch. 6: 7 cut sets, rare 4.502710e-3, MCUB = exact 4.497212e-3, Fussell-Vesely set |
| `eosat1_rbd_beacon.yaml` | 3.30: UHF beacon lifeline 0.8787 / 0.9452 |
| `eosat1_fmeca.yaml` | ch. 5 and Appendix B: 27 rows, 17 critical, 6 SPF, 25 at PN 3, 16 on the tailored scale, 0 missing references, Spearman 0.90, process CN |
| `eosat1_derating.yaml` | H5 (56.7 V, 63 V, 0.54) and ch. 10 (ECSS ceramic 0.52 / 0.44, tantalum 68.0 V, monitors 0.944 / 0.400 / 0.523, Tj 90 C, theta 33.3 K/W) |
| `eosat1_partscount_tier2.yaml` | 4.12: SpaceCDF Tier-2 chain 16.6 per 1e6 h, MTBF 60 241 h, R(3 y) 0.646 |

95 D4 values, all reproduced (VALIDATION.md §3). The tests also import the D4 scripts
(`ch02`, `ch03`, `ch05`, `ch10`) read-only, without writing bytecode into `books/`, and compare
row by row.

## How D4 and the S-volumes call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "dependability" / "src"))
from c2o_dependability import build, rbd_R, RateTable, r_cold_pair, fit_to_lambda
from c2o_dependability.cases import run_case

res = run_case(".../tools/dependability/examples/eosat1/eosat1_rbd_mission.yaml")
R3 = res.data["numbers"]["R@3 yr"]                                     # 0.830295
```

* **D4** Ch. 2-6, 10 and Appendix C: replace the closed forms in `ch03_rbd_eosat1.py`,
  `ch05_fmeca.py`, `ch06_fta.py` and `ch10_derating.py` with these calls or the shared example
  cases, and put `c2o-dependability validate --report md` in Appendix C.
* **S-volumes**: write subsystem FMECA rows in the `c2o.dependability.fmeca/1` schema with the
  same rate table, so the rows merge into the system worksheet.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 configuration
values, including the FDIR rules and monitoring tables used by the FMECA traceability check,
are read through `c2o_core.eosat1` as data. The SpaceCDF rate table and SpaceCDF's
`block_reliability` (both MIT) are read as data and source text in the tests.

## Unit supply ranges (added 15 December 2026)

`c2o-dependability supply --input <case>` (schema `c2o.dependability.supply/1`) compares each
unit's stated input voltage range with the range of the bus that feeds it. A unit whose range does
not cover the bus is listed as a design-review finding with the gap in volts; the tool proposes no
fix and a finding never fails the case. A unit with no stated range is an open row. A unit is typed
(`input: {min, max}` with its `source`) or read from a GenCube part record (`part: <designator>`
with the case key `mission`), which needs `gencube.core`.

`examples/eosat1/eosat1_supply_ranges.yaml` reads the 24.0 to 33.6 V bus from `eps.yaml` and reports
two findings: the reference S-band transceiver (11 to 28 V) and the iodine thruster unit (12 to
28 V), each 5.6 V short of the full-charge bus. Both are taught as design-review findings; the
configuration is not changed.

## Not yet built

* FMEA without criticality (clause 4.3a rule is in the scheme file but not selectable), the
  HSIA worksheet, and CSV export of the worksheet and critical-item list for Appendix B.
* Seeding FMECA rows automatically from `sim/configs/eosat1/fdir/` and the scenario catalogue
  (rows are written by hand; the FDIR rules are only used for the traceability check).
* Life-data analysis (Weibull MLE and rank regression with censoring) and demonstration-test
  sizing beyond the success-run and chi-square helpers (D4 Ch. 7).
* Dynamic fault-tree gates (cold-spare, priority-AND); the RBD gives the cold-standby value.
* Standby groups with non-exponential lives or one-shots; correlated rate uncertainty between
  blocks.
* MIL-HDBK-217F part-stress models and pi tables; derating rules for diodes, connectors and
  wire (EEE-INST-002 W1, MSFC-STD-3012A harness derating of D4 Ch. 13), PEM rules, the ECSS
  transient rules and the 125 C FET exception.
* The Langer and Bouwmeester (2016) CubeSat reference class is cited only: its abstract gives no
  parameter values and the full text was not reachable, so it is not a benchmark.

## Validation

`VALIDATION.md` (generated by `c2o-dependability validate --write`) lists the 27 benchmarks
(D1 §15.4.6, the GSFC CubeSat Weibull, NASA Fault Tree Handbook §10.2, EEE-INST-002 Table 4,
ECSS-Q-ST-30-11C Rev.2 Table 6-1, closed forms and D4 consistency cases), the method status
table, the 95 reproduced D4 values, the independent-route checks and the findings.

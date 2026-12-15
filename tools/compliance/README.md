# c2o_compliance

Tool T20 of `tools/TOOL_MAP.md`: the debris-mitigation compliance evidence for volume L2
(*Space Sustainability*), also used by L1 as licence-filing evidence. It computes the numbers a
filing needs (post-mission lifetime, re-entry casualty expectation, collision probabilities),
judges them against rule sets kept as data (ISED SMSE-009-26, ESA ESSB-ST-U-007, IADC 2025,
FCC 22-74), and places SpaceCDF's Phase A `assess_disposal` result and any imported DAS or
DRAMA result beside each row. MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only). `spacecdf-common` (MIT, `design/packages/spacecdf-common`)
is used in process for the NRLMSIS 2.1 table, the dated solar cycle, `assess_disposal` and
`reentry_casualty`; in a C2O checkout it is found without installing. Without it, the CIRA-72
routes still work and the SpaceCDF routes raise `SpaceCDFUnavailable`.

```
pip install -e tools/c2o_core -e tools/compliance       # add --break-system-packages if needed
pytest tools/compliance/tests                           # also runs without installing
c2o-compliance validate --report md                     # validation appendix table
c2o-compliance validate --write tools/compliance/VALIDATION.md
```

## What it does

| Area | Functions | Method | Status |
|---|---|---|---|
| Density | `atmosphere.cira72`, `k_activity`, `nrlmsis_table`, `spacecdf_density` | CIRA-72 exponential table (the configuration's method; x0.35 solar minimum), a log-linear F10.7 scaling through prop.yaml's two anchors, SpaceCDF's NRLMSIS 2.1 global-mean table with the CIRA shape joined below 150 km | data from `data/` (SHA-256 checked) and SpaceCDF |
| Lifetime | `lifetime_circular`, `lifetime_eccentric`, `lifetime_quadrature`, `lifetime_exponential_closed_form`, `probabilistic_lifetime`, `spacecdf_lifetime` | da/dt = -rho sqrt(mu a)/B to the re-entry altitude; orbit-averaged Gauss equations for a and e; ensemble over solar-cycle start phase and density model with p50/p90 (ESSB-ST-U-007 6.2 f-g) | validated (closed form, published CanX-7 re-entry) |
| Disposal delta-v | `perigee_lowering_dv` | vis-viva, first-order check | engineering estimate |
| Casualty | `mean_projected_area`, `impact_energy`, `casualty_area`, `casualty_expectation`, `population_density`, `spacecdf_screen` | 15 J filter at sea-level terminal speed; A_c = sum n (0.6 + sqrt A)^2; E_c = A_c x population density | validated (closed form, HST order of magnitude); the survivor list is an input |
| Collision | `flux_from_spatial_density`, `cross_section`, `expected_impacts`, `probability`, `flux_from_reference` | N = F A t, P = 1 - exp(-N); flux from S v or calibrated on a published cumulative probability | validated against closed forms only |
| Rules | `load_rules`, `evaluate`, `load_evidence` | rule files with clause, comparator, limit, statistic (`worst`, `p50`), `applies_if`; imported results of standard tools | data |
| Cases and CLI | `cases.run_case`, `c2o-compliance` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a rule or a reproduced number fails | |

Each result prints the method's validation status (`methods.py`, i18n key
`compliance.status.<method>`). A test keeps that label in step with the benchmark files: a
method is "validated" only if a published or closed-form benchmark covers it.

### The code holds no limits

Rule sets are YAML files in `src/c2o_compliance/data/` (schema `c2o.compliance.rules/1`),
listed in `data/MANIFEST.yaml` with their SHA-256:

| id | Document | Rules |
|---|---|---|
| `ised` | ISED SMSE-009-26 (April 2026), read on the ISED page 2026-12-04; rows added 2026-12-15 from research file 02 | D6 (Pc < 1e-3 large, < 1e-2 small, operational life), D9 (10 cm), D10 (5 years), D11 (P disposal >= 0.90) as read on the page; D15 (active propulsion above a 600 km apogee), D14 (avoidance capability by any technology), D1 (30 km environment assessment), D4 and D5, D7, D8 as declared checklist rows; D3, D13, D16, D18, D19, D20 as information rows |
| `esa` | ESSB-ST-U-007 Issue 1 Rev. 0 (2023), ESSB-ST-U-004 | 5.4.2.3 a.1 (lifetime < 5 yr, p50 over a solar cycle), a.2 (cumulative Pc > 1 cm < 1e-3), 5.4.1.1, 5.3.2.2, 5.5, 5.3.3.5, 5.3.3.3 h |
| `iadc` | IADC-02-01 Rev. 4 (2025) | 5.3.2 (25 years, 0.90, 1e-4) |
| `fcc` | FCC 22-74 | 47 CFR 25.283(e) (5 years) |

Every rule has a status `V` (source read; date in `checked`) or `C` (to confirm: the report
marks it `[TO CONFIRM]`). A user may pass their own rule file path in `rule_sets`.

The ISED decision number is settled: the ISED page reads SMSE-009-26 (checked 2026-12-04).
SpaceCDF's `disposal.py` still says "SMSE-009-26 or SMSE-005-26: to be confirmed"; that note can
be dropped there.

### The ISED rows, their source and confidence

Every row of `rules_ised_smse_009_26.yaml` carries `source` and `confidence` (`confirmed`: read on
the page for this tool; `extracted`: read through a fetched copy for research file 02; `assumed`).
Rows that are not confirmed have status C, print `[TO CONFIRM]`, and their note ends "Wording to be
confirmed against the decision text" in both languages. `c2o-compliance rules ised` lists the
source, confidence and note of each row, and a report prints the notes under its table.

D15 changed on 2026-12-15. The earlier file read it as a collision-avoidance capability above
600 km. Research file 02 and SpaceCDF's disposal check read it as active propulsion above 600 km,
with D14 as the capability by any technology. The file now follows that reading (measures
`has_propulsion` and `collision_avoidance_capability`), with both rows at status C until the
decision text is read. The checklist rows take their values from `declared:` (`ssa_registration`,
`collision_assessment_documented`, `conjunction_procedures`, `environment_assessment_radius`); a
row that is not declared stays open and fails nothing. Rows of `kind: information` are listed and
never judged.

For EOSAT-1 the six earlier verdicts are unchanged (D15 stays not applicable at 513 km). D14 is a
new pass on the declared avoidance capability, and D1, D4 and D5, D7 and D8 are new open rows.

### Legal notice

Every report, in every format, and the `rules` listing carry a general notice: the content is
provided for education, is no legal advice, has not been reviewed by a legal or export-control
office, and must be checked against the current text and with the authority concerned. The wording
is held once, in `i18n/en.yaml` and `i18n/fr.yaml` under `compliance.legal_notice`, and printed
between `<!-- legal-notice:v1 -->` and `<!-- /legal-notice:v1 -->`.

### Conventions

* **Units.** SI inside. Case files give dimensional values as strings (`"513 km"`,
  `"77.9 kg/m^2"`, `"2 yr"`, `"7.6 km/s"`) or `{eosat1: <file.yaml:key>}`; a bare number is
  refused. c2o_core has no flux or number-density unit yet, so those are numbers in keys that
  carry the unit: `flux_per_m2_yr`, `spatial_density_per_km3`, `value_per_km2`.
* **Altitudes** are above the WGS-84 equatorial radius (prop.yaml's convention); `mu` is
  398 600.4418 km^3/s^2; a year is 365.25 days.
* **Statistics.** A rule judged on `worst` takes the largest value under a ceiling and the
  smallest under a floor, over every case the analysis computed (activity cases, ensemble
  percentiles). ESA's lifetime rule takes `p50`. A missing statistic leaves the row `open`.
* **Imported results** (`c2o.compliance.evidence/1`, see `examples/evidence_template.yaml`) are
  typed from the user's own DAS, DRAMA/OSCAR, ARES, SARA, MASTER or ORDEM run. The tool never
  ships or runs those programs (usage agreements; TOOL_MAP principle 8). When an imported verdict
  differs from the computed one the report says so.

## Command line

```
c2o-compliance lifetime  --input examples/eosat1/eosat1_lifetime.yaml [--out DIR] [--plot]
c2o-compliance casualty  --input examples/eosat1/eosat1_casualty.yaml
c2o-compliance collision --input examples/eosat1/eosat1_collision.yaml
c2o-compliance report    --input examples/eosat1/eosat1_report.yaml     # the evidence table
c2o-compliance run       --input <any case>                             # dispatch on the schema line
c2o-compliance decay     --altitude "513 km" --b "77.9 kg/m^2" --scale 0.35
c2o-compliance decay     --altitude "513 km" --perigee "390 km" --b "77.9 kg/m^2" --model nrlmsis_table --f107 70
c2o-compliance dv        --altitude "513 km" --perigee "390 km"
c2o-compliance rules     [ised|esa|iadc|fcc|PATH]
c2o-compliance methods
c2o-compliance validate  [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot`. Exit status 1 when a rule
verdict is FAIL, a `reproduce:` number is missed or a benchmark fails. `open` and
`not applicable` rows do not fail the run.

### Case files

| Schema | Keys |
|---|---|
| `c2o.compliance.lifetime/1` | `ballistic_coefficient` or `mass` + `drag_coefficient` + `drag_area`; `orbits [{name, altitude} or {name, apogee, perigee}]`; `reentry_altitude` (120 km); `activity [{name, model: cira72 / cira72_f107 / nrlmsis_table / spacecdf, scale, f107, scenario, start_year}]`; `probabilistic {orbits, models, phases, b_multipliers, cycle {mean, amplitude, period}, limit}`; `second_route`; `disposal_dv` |
| `c2o.compliance.casualty/1` | `inclination`, `population {model: world_mean / spacecdf_band, value_per_km2}`, `ke_threshold`, `human_area`, `fragments [{name, n, mass, area or shape (sphere, sphere_shell, disc, cylinder, box) with radius / length / edges / material_density, drag_coefficient, impact_energy}]`, `spacecdf_components [{name, mass_kg, quantity}]` |
| `c2o.compliance.collision/1` | `phases [{name, measure, flux_per_m2_yr or spatial_density_per_km3 + relative_speed or flux_from_reference {probability, area, duration} or spacecdf_altitude; area or areas [a1, a2] or hbr; duration or duration_from {case, orbit, activity}}]` |
| `c2o.compliance.report/1` | `mission {name, apogee, operations}`, `rule_sets`, `lifetime {case, orbit, natural_orbit}`, `casualty {case}`, `collision {case}`, `declared {<measure>: {value, source}}`, `evidence [files]`, `spacecdf {altitude, mass, launch_year, operations, has_propulsion, bus_area, smallest_dimension, sail_area, scenarios}` |
| `c2o.compliance.evidence/1` | `tool`, `version`, `date`, `file`, `note`, `results [{measure, statistic, value}]` |

Every case may carry `reproduce: [{path, value, abs or rel, source}]`: published numbers the
result must reproduce (a dotted path into the result). The EOSAT-1 examples use it to hold the
L2 numbers.

## EOSAT-1 examples (`examples/eosat1/`)

| Case | Reproduces (books/L2) |
|---|---|
| `eosat1_lifetime.yaml` | H1a 4.95 yr, H1b 14.15 yr, H3a 1.46 yr, H3b 4.17 yr, H2 34.32 m/s, H2b 3.58 km per m/s |
| `eosat1_lifetime_solar_cycle.yaml` | Chapter 5 ensemble: natural p50 4.83, p90 7.22, model A/B p50 4.71/5.43, share 0.45; disposal p50 1.63, p90 3.49, range 0.62-4.39 yr (about a minute) |
| `eosat1_lifetime_nrlmsis.yaml` | Chapter 5 model B at constant F10.7: 5.45, 29.23, 6.58 yr (not prop.yaml's 4.7, 33, 7.2) |
| `eosat1_casualty.yaml` | Chapter 8 heating x0.6: four flywheels, 43.7 J, A_c 1.6526 m2, E_c 2.66e-5 |
| `eosat1_casualty_ti_tank.yaml` | WE 8.3: Ti tank 16.8 m/s, 20.6 J, A_c 0.477 m2, E_c 7.67e-6 |
| `eosat1_collision.yaml` | Chapter 9 C2i 5.13e-5, C4a flux 4.15e-4, C4g 1.78e-4, 1.30e-4, 3.71e-4, 4.40e-4, 1.26e-3 |
| `eosat1_report.yaml` | Table 4.2 verdicts: lifetime with disposal compliant (4.17 yr worst, 1.63 yr p50), disposal probability 0.92 [EXTENSION X-6], casualty and collision below their limits, passivation open; no FAIL |

## How L2 and L1 call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "compliance" / "src"))
from c2o_compliance import density_fn, lifetime_circular, lifetime_eccentric, probabilistic_lifetime
from c2o_compliance.cases import run_case

t = lifetime_circular(513e3, 77.9, density_fn("cira72", scale=0.35))           # 14.15 yr
p = probabilistic_lifetime(513e3, 390e3, 77.9).percentiles["p50_yr"]           # 1.63 yr
res = run_case(".../tools/compliance/examples/eosat1/eosat1_report.yaml")      # evidence table
```

* **L2** Chapters 3, 5, 6, 8, 9 and Appendix C: the stand-in functions of `00_baseline_check.py`,
  `ch05_lifetime_compliance.py`, the casualty arithmetic of `ch08_demise_screen.py` and the
  exposure arithmetic of `ch09_collision.py` give the same numbers through this API (tests
  import the book scripts read-only and compare); Appendix C can quote
  `c2o-compliance validate --report md`.
* **L1** licence filing: `c2o-compliance report` with the `ised` rule set, plus the operator's
  DRAMA or DAS result imported as evidence.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports) and nothing opens a network
connection. EOSAT-1 configuration values are read through `c2o_core.eosat1` as data.
SpaceCDF (MIT) is imported in process. The tests import two L2 analysis scripts read-only (with
bytecode writing off) only to show that the book prototypes and the tool agree.

## Not yet built

* **Demise analysis.** Which parts survive re-entry is an input (the user's list, SpaceCDF's
  material rules, or an imported DAS/DRAMA-SARA result). L2's `ch08_demise_screen.py` heating
  model is not ported; it has no published comparison case yet (L2 Table C.3, D4).
* **Native importers** for DAS, DRAMA/OSCAR, ARES, SARA, MASTER and ORDEM output files. Results
  are typed into `c2o.compliance.evidence/1` YAML for now.
* **A published numerical collision case** (for example an ORDEM or MASTER flux for a stated
  orbit with the resulting probability). The collision method is validated against closed forms
  only.
* **Observed-decay benchmark on the CIRA-72 route** (L2 Table C.2, V4): a CubeSat with public
  element sets, fitted B and predicted re-entry date. The CanX-7 case covers the SpaceCDF route
  only, and it is that model's own calibration case.
* **T11 `orbenv` and T12 `mmod` hand-off.** The TOOL_MAP spec puts T11 lifetime and T12 flux
  under this report. Both were being built in parallel, so this tool takes their numbers as
  plain inputs (`flux_per_m2_yr`, `duration`, declared values) and implements the lifetime
  routes it needs locally. When they settle, the lifetime and flux phases can call them.
* **Brightness, footprint index, SSR self-assessment and screening LCA** (L2 Appendix C, C.4-C.6),
  which Appendix C proposes for this package but the tool map does not list.
* **Passivation evidence** (stored energies, ESA 5.3.2.2): only a declared probability is accepted.
* NASA-STD-8719.14C rule set (its numerical requirements were not read for this build).

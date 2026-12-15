# c2o_launch_if

Tool T19 of `tools/TOOL_MAP.md`: launch interface compliance and procurement sheets for volume
V2 (*Launch: Interfaces and Procurement*), also used by S1 and L1. It checks a spacecraft against
a dispenser slot and the launch requirement documents, writes the compliance matrix, hands the
random-vibration test case to T5 `testlevels`, and produces a procurement sheet. MIT licence
(`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `pyyaml`,
`matplotlib` (figures only). Optional extra `[levels]`: `c2o-testlevels`, to run the test-level
case it hands over.

```
pip install -e tools/c2o_core -e tools/launch_if      # add --break-system-packages if needed
pytest tools/launch_if/tests                          # also runs without installing
c2o-launch_if validate --report md --write tools/launch_if/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/launch_if/src` on `sys.path`;
the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method | Status |
|---|---|---|---|
| Dispenser fit and compliance matrix | `cases.run_fit`, `dispensers.load_dispenser`, `find_rule` | Table checks against data-file rows: mass, rail length and width with tolerance, envelope, stowed protrusions beyond the rail plane, CG box (with an axis map), deployables and first-RF delays, RF and propulsion inhibit counts, switches, RBF, battery protection, outgassing, prohibitions, tip-off design rate, ejection band. Margins via `c2o_core.margins` | validated (data rows against the published documents) |
| Mass properties | `composite_cg`, `cg_after_removal`, `cg_shift`, `box_use`, `box_inertia` | Moment sums; CG box use per axis | validated (Engineering Statics Ex. 7.5.3) |
| Tip-off bound | `tipoff_rate`, `tipoff_rate_closed_form`, guided fraction | omega = I^-1 (e x m v z), checked by m v e / I | engineering estimate |
| Inhibits | `FaultTree`, `min_cut_sets`, `min_cut_sets_exhaustive`, `analyse` | Minimal cut sets by Boolean expansion with absorption, checked by exhaustive subset search; inhibit count = smallest cut set with software and timer events taken as occurred | validated (NUREG-0492 pressure tank) |
| Separation timeline | `TimerDesign`, `min_nominal`, `tolerance_covered`, `single_timer_for_rf` | Timer + steps or a transmitter timer; nominal = required / (1 - tolerance) | engineering estimate |
| ICD register | `cases.run_icd` | Parameter rows (values may be EOSAT-1 references), TBD / TBC / non-compliant counts, burn-down rate | counting only |
| Procurement sheet | `cases.run_procurement`, `procurement.*` | Order-by = need-by - lead time - margin; late / order-now flags; minimum grade; totals; export classification field left for L1 | engineering estimate |
| Test levels to T5 | `test_levels:` in a fit case | Writes a `c2o.testlevels.random/1` case and runs it when `c2o_testlevels` is installed | uses T5's validation |

"Validated" means a status-V benchmark passes for that method (`VALIDATION.md` section 2).
Methods without one print "engineering estimate" in their output and may not close a
verification item (TOOL_MAP principle 6).

### The code holds no limits

Every mass limit, rail dimension, CG box, protrusion allowance, delay and inhibit count is a row
in a data file of schema `c2o.launch_if.dispenser/1`, with the clause it was read from and a
status (`V` read in the document, `C` to confirm). A test checks that no such number appears in
the source.

| id | Document | File |
|---|---|---|
| `cds-14.1` | Cal Poly CubeSat Design Specification Rev. 14.1 (Feb 2022) | `cds_rev14_1.yaml` |
| `exopod-nova` | Exolaunch EXOpod Nova User Manual Rev. 1.2 (June 2024) | `exopod_nova_rev1_2.yaml` |
| `jssod` | JAXA JEM Payload Accommodation Handbook Vol. 8, JX-ESPC-101133-E, Rev. E (April 2023) | `jssod.yaml` |
| `nrcsd` | Nanoracks NRCSD IDD, NR-NRCSD-S0003 (29 May 2018), all rows status C | `nrcsd_s0003.yaml` |
| `lsp-317` | NASA LSP-REQ-317.01 Rev. B (2014) | `lsp_req_317_01b.yaml` |
| `part-grades` | Ordered EEE part / unit grades for procurement (all status C) | `part_grades.yaml` |

Most values were read with WebFetch on 2026-12-04. On 2026-12-15 the J-SSOD file was rewritten
from the handbook PDF, the CDS Appendix B drawings for 3U, 6U and 12U were read as page images
(340.5, 366.0 and 366.0 mm), and rows for 1U, 1.5U, 2U and 3U were added to the CDS, EXOpod Nova,
J-SSOD and NRCSD files. Rows with status C (the small-slot rows taken from a text extraction, the
EXOpod protrusion face assignment, "a timer is not an inhibit", every NRCSD row, every part-grade
definition) are flagged `[TO CONFIRM]` in output and listed in VALIDATION.md section 4.

The J-SSOD W6U has two slots because clause 2.1.5(1) of JX-ESPC-101133-E gives one mass limit per
permitted length: `W6U-340` (340.5 mm, 10.2 kg) and `W6U-366` (366.0 mm, 10.8 kg). Both are the
ballistic number limit of clause 2.1.5(2) written as a mass. The 6.8 kg of the earlier file came
from a web page and is in neither Rev. E nor Rev. C. For lengths, the CubeSat Design
Specification Rev. 14.1 gives 366.0 mm for 6U and 12U; Exolaunch calls 340.5 mm the standard
length and 365.9 mm the XL length, so a fit case has to name the dispenser's own slot. A user may pass the path
of their own dispenser ICD file wherever an id is accepted. `data/MANIFEST.yaml` holds the
SHA-256 of each file; a shipped file whose checksum does not match is refused. After editing a
data file, recompute its `sha256` field (`sha256sum src/c2o_launch_if/data/<file>`).

`rules_from:` in a case names the documents whose rules apply, in order (the first that has a
rule wins). For EOSAT-1 in an EXOpod Nova slot the case uses `[cds-14.1, exopod-nova]`: the slot
dimensions come from Exolaunch and the inhibit and timer rules from the CDS, as V2 Ch. 4 and 5 do.

### Ground-leg inhibits

An inhibits case may say which leg of the supply each inhibit opens: `events: {SWC: {leg: negative}}`
at the top of the case or inside a path (`negative` is the return, or ground leg), with an optional
`wire_length` from the battery to that inhibit. The table then reports, for each path, the fewest
ground-leg inhibits on any route to the hazard. When a document in `rules_from` holds
`ground_leg_inhibits_min` or `battery_to_first_inhibit_wire_max_mm` (the shipped `nrcsd` file does,
status C), each path with a `required` count is also checked against it. EOSAT-1 states its X2
chain (SW-A and SW-B in the positive line, SW-C in the return) and is judged under CDS Rev. 14.1,
which has no ground-leg rule, so its verdicts are unchanged.

### Legal notice

Every case output and the dispenser list carry a general notice: the content is provided for
education, is no legal advice, has not been reviewed by a legal or export-control office, and must
be checked against the current text and with the authority concerned. The wording is held once,
in `i18n/en.yaml` and `i18n/fr.yaml` under `launch_if.legal_notice`, and is printed between the
markers `<!-- legal-notice:v1 -->` and `<!-- /legal-notice:v1 -->`. Results in JSON or YAML carry
it under `notice` in both languages.

## Command line

```
c2o-launch_if fit         --input examples/eosat1/eosat1_fit_exopod_6uxl.yaml [--out DIR] [--plot]
c2o-launch_if massprops   --input examples/eosat1/eosat1_massprops.yaml
c2o-launch_if inhibits    --input examples/eosat1/eosat1_inhibits.yaml
c2o-launch_if timeline    --input examples/eosat1/eosat1_timeline.yaml
c2o-launch_if icd         --input examples/eosat1/eosat1_icd.yaml
c2o-launch_if procurement --input examples/eosat1/eosat1_procurement.yaml
c2o-launch_if run         --input <any case>             # dispatch on the schema line
c2o-launch_if dispensers [ID]
c2o-launch_if cutsets --top "and(or(SWA,LIGHT),PA_SW)" --not-credited PA_SW
c2o-launch_if validate [--report md|json|yaml] [--write VALIDATION.md]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR` (writes
`<kind>_result.<fmt>`, appends rows to `DIR/NUMBERS.md`, and writes attachments such as
`testlevels_random_case.yaml`), `--plot` (fit cases: allowance used per check). Exit status 1 when
a compliance line or a check fails.

### Case files

Every case starts with `schema: c2o.launch_if.<case>/1`; unknown keys are errors. Quantities are
strings with units (`"12.4 kg"`, `"-5.1 mm"`, `"30 s"`), `{value: [...], unit: ...}` for vectors
and matrices, or `{eosat1: <ref>}` (config keys such as `prop.sc_dry_mass_kg`, or extension keys
from overlay files listed under `extensions:`). A list where one quantity is expected is summed
(wet mass = dry + propellant). A bare number for a dimensional quantity is refused.

| Schema | Keys |
|---|---|
| `fit/1` | `dispenser`, `slot`, `rules_from`, `spacecraft {name, mass, envelope, envelope_schematic, axis_map, cg, stowed [{name, face, outer or centroid + thickness}], timers (inline or {case, design}), inhibits / propulsion_inhibits (inline tree or {case, path}), deployment_switches, rbf, battery_protection, outgassing {tml_pct, cvcm_pct}, propulsion, pressure_vessel, powered_off_until_deployment, detumble_design_rate, ejection_velocity}`, `mass_table [{dispenser, slot}]`, `test_levels {environment, standard, models, workmanship_floor, expected_grms, tolerance_grms}`, `manual_lines [{clause, requirement, value, method, verdict, note}]` |
| `massprops/1` | `mass` + `cg` or `parts [{name, mass, position}]`, `remove`, `moves [{name, mass, displacement, axis}]`, `inertia`, `envelope`, `box_inertia_mass`, `cg_box {dispenser, slot, axis_map}`, `ejection {velocity, rate_limit, wheel_axis_capacity, offsets [{name, offset, axis}]}` |
| `inhibits/1` | `rules_from`, `events {name: {leg: positive or negative, wire_length, note}}`, `paths {name: {hazard, events, gates, top, not_credited, required (int or {rule}), stages}}` |
| `timeline/1` | `rules_from`, `designs [{name, deploy_timer, rf_steps [{name, dt}], tx_timer}]`, `tolerances` |
| `icd/1` | `rows [{section, parameter, value, unit, source, owner, status, fmt}]`, `burn_down_months` |
| `procurement/1` | `launch` (date, optional), `as_of`, `margin`, `warn`, `min_grade`, `grades` (file), `currency`, `items [{id, name, subsystem, qty, unit_mass, unit_cost, lead_time, grade, min_grade, need, supplier, export_class, note}]` |

Values `TBC` or `TBD` give an `open` line. Dates are ISO dates or `"L-300 d"`, `"L-14 week"`,
`"L-6 month"` (30.44 d per month, the V2 Ch. 5 convention). A tree gate is `and`, `or` or
`k_of_n: [k, [children]]`; a string is a gate if `gates` defines it, otherwise a basic event.

## EOSAT-1 examples and the V2 numbers they reproduce

`examples/eosat1/v2_extensions.yaml` holds the values V2 uses that the configs do not define (S1
E-10 CG and wing stack, A5 ejection velocity, the manual/09_leop.md step durations, X8 and X8b
timers), each labelled `[EXTENSION]` by the loader. `tests/test_launch_if_book.py` asserts:

| V2 source | Numbers | Example |
|---|---|---|
| H1, Table 4.2 | wet mass 12.378 kg (dry 12.0 kg + the 0.378 kg iodine load of prop.yaml, as V2 now uses); margins -0.378 (CDS 6U), +1.622 (EXOpod 6U), +3.622 (6UXL), -1.578 (J-SSOD W6U at 366.0 mm, limit 10.8 kg), -4.398 kg (J-SSOD in-line 6 x 1.33), and their % of limit | `eosat1_fit_exopod_6uxl.yaml` |
| Ch. 4 envelope, CG | +25.5 mm over the 6U rail, +0.1 mm over 6UXL, -0.3 mm rail width, 6.4 mm standoff, wing 14.85 mm beyond the rail plane with 24.65 mm spare, CG box use (0.0, 11.3, 0.6) % | same |
| Ch. 4 mass properties | battery move 1.45 mm and 14.6 %, box inertia (0.185, 0.144, 0.061), tip-off 30.2 deg/s, guided fraction 0.33, H 0.0314 N m s (0.8 of a wheel axis), 5 mm cases 29.6 / 35.5 deg/s and 0.34 / 0.28 | `eosat1_massprops.yaml` |
| Ch. 5 ICD | 29 rows, 4 TBD, 6 TBC, 1 non-compliant, 1.67 items/month | `eosat1_icd.yaml` |
| Ch. 3 / Ch. 5 | protoflight random 8.19 grms (through T5) | fit case `test_levels` |
| Ch. 10, H4 | first RF 31.67 min, shortfall 13.33 min, single timer 2600 s, X8 extra silence 13.33 min, X8b covers 3.23 % / 2.17 %, minimum timers for 0.1-5 % tolerance | `eosat1_timeline.yaml` |
| Ch. 10 cut sets | RF as written: inhibit count 1 (V2-DR-12); corrected 3; deployment 3; propellant activation order 6, with seat leaks 2 (six sets), single command 5. V2's own brute-force search is run on the tool's trees as the second route | `eosat1_inhibits.yaml` |

`eosat1_fit_cds_6u.yaml`, `eosat1_fit_lsp.yaml` and `eosat1_procurement.yaml` show failing cases
(over the CDS 6U mass; propulsion and a pressure vessel under LSP-REQ-317.01; two late orders
under the illustrative lead times). The procurement example's lead times, need-by dates and
grades are assumptions for teaching, not quotes.

### Disagreements with V2 (the book is not edited)

1. **Dry-CG shift.** V2 `ch04_dispenser_fit.py` gives -1.64 mm as -m_p z_p / m_dry with the
   0.378 kg iodine load at z = 52 mm from the geometric centre. The wet CG is at z = +0.4 mm, so
   the lever arm is 51.6 mm and the shift is **-1.63 mm**. The tool is right. Both round to
   -1.6 mm.
2. **Tip-off bound.** V2 uses I_xx alone: 30.1 deg/s. `aocs.yaml` gives products of inertia, and
   the full-tensor solve differs by 0.1 deg/s. The difference is inside the estimate's accuracy;
   the tool prints both, and its closed form reproduces V2 exactly.

No other V2 number checked here differs.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports). EOSAT-1 configuration values
are read through `c2o_core.eosat1` as data. The tests read V2's result JSON files and import
`ch10_inhibits.py` read-only (bytecode writing off); they write nothing into `books/`. The
SpaceCDF Phase A limiting case imports the MIT `spacecdf_common.models.cubesat_standards`.

## Not yet built

* SpaceX RPUG Table 4-10 transmitter turn-on delay interpolation (V2 Ch. 2, 10): the table is
  SpaceX copyright, so it would need a user-supplied data file.
* Separation-switch debounce against ejection time and the quiescent-drain allowance (V2 Ch. 10
  sections 3 and 4); hard-body radius for appendages deployed inside 24 h (V2 Ch. 2).
* Ejection velocity as a function of mass (EXOpod Fig. 15 is a chart only; the band is used).
* The pressure-system and separation-geometry modules of V2's planned `launchkit` (`pressure`,
  `sepgeo`): outside T19's spec; V2's scripts remain the reference.
* Deliverables timeline against L-x (V2 Fig. 5.2) and the TBD burn-down simulation (Problem 5.5).
* Export of the compliance matrix to T1 `se_trace` VCD rows and to T2 `review_pack`.
* Procurement: CSV export, cost escalation and currency conversion, export classification (L1).
* A published benchmark for the tip-off bound, the timer arithmetic and the procurement dates;
  until one is found these stay engineering estimates.

## What c2o_core should gain

* `units`: `week` and `month` time units (a local helper in `procurement.duration_days`).
* `casefile.load_case`: an option to keep resolved EOSAT-1 references distinguishable from bare
  numbers a user typed (`caseio.Q` here), and native support for an `extensions:` key (struct and
  launch_if both add it locally).
* `data`: a manifest/checksum reader for a tool's own `data/` folder (`datafiles.py` here
  duplicates struct's helper).
* `eosat1`: an extension with a list value and a `unit` is not converted to SI (only scalars
  are); the provenance of extension values carries an absolute path.
* `eosat1.mass_properties.cg_m` is `None` for EOSAT-1 (no `cg_m` in `aocs.yaml`); V2 takes the
  CG from S1 E-10 through an extension.

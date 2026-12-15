# C2O engineering tools: tool map

**Status:** written 2026-12-01 as the plan for Franz Newland; status lines corrected 2026-12-15.
All of T0 to T25 and the web host `c2o_web` are built at P1 scope in `tools/` (27 packages). Each
package README lists what is not yet built, and sections 3 to 5 below keep the plan as written.
**Scope:** the Python tools in `tools/` (MIT, `tools/LICENSE`) that engineers use for spacecraft
design, development and assembly-integration-test (AIT) work, and that the 17 new volumes of the
open space book series use for their worked examples, problems and validation appendices
(`books/kit/DRAFTING_BRIEF.md` §8).
**Companion document:** `docs/plan_2026-11/R1_design_tools.md` (30 Oct 2026) covers the
design-side tool survey (SpaceCDF, COMET, Capella, SysML v2, KiCad, CadQuery, F′, Orekit, GMAT,
StrictDoc). This map does not repeat it; where R1 already decided something (for example F′ as
the flight-software generation target, Orekit as the verification-grade astrodynamics worker), the
tool here follows that decision.

Every reference in §6 carries a status: **V** = looked up and confirmed on 2026-12-01 (or in R1 on
2026-10-30, marked R1); **C** = known identifier not yet confirmed in this pass, to be checked
before any volume cites it. The web-search budget for this pass ran out before every C item could
be confirmed.

---

## 0. What already exists (so nothing is written twice)

| Where | Licence | What it already does that a tool must reuse or agree with |
|---|---|---|
| `sim/packages/smo-common/.../orbit/` (`propagator.py`, `eclipse.py`, `contacts.py`) | GPL-3.0 | SGP4 propagation from the canonical TLE, conical umbra/penumbra shadow, station contacts, ΔV application by element refit |
| `sim/packages/smo-simulator/.../models/thermal_network.py` + `subsystems/tcs.yaml` `network:` | GPL-3.0 | 16-node lumped network (conduction, external radiation, internal radiation, dissipation, heaters), explicit Euler with stability sub-stepping, plate Earth view factor; design note `docs/plan_2026-11/THERMAL_MODEL.md` |
| `sim/.../models/eps_basic.py` + `subsystems/eps.yaml` | GPL-3.0 | Array loss stack (K = 292 W/m² BOL, 267.9 W/m² 3-year EOL), SADA tracking, BPX 100 Wh battery with linear OCV, coulombic efficiency, CV taper |
| `sim/.../models/aocs_basic.py`, `aocs_estimator.py` + `aocs.yaml` | GPL-3.0 | Inertia tensor, 4-wheel pyramid, MTQ 1.6 A·m², disturbance set (residual dipole, drag, SRP), mode pointing sigmas (NOMINAL 0.020°, FINE_POINT 0.007°) |
| `sim/packages/smo-rfsim/.../channel/link_budget.py`, `sim/tools/link_budget_ladder.py`, `sim/docs/LINK_BUDGET_AND_RATES.md` | GPL-3.0 | Ground-side and space-link budget, three-tier rate ladder |
| `sim/tools/power_budget.py`, `pass_gap_analysis.py`, `orbit_tools.py` | GPL-3.0 | Verification of the *flying* configuration: year-long beta sweep (\|β\| 20.8–31.2°, eclipse fraction 0.351–0.372), EOL orbit-average generation 45.1 W at worst β against 28.8 W nominal load; contact statistics |
| `sim/configs/eosat1/fdir/`, `scenarios/`, `docs/EOSAT1_Failure_Modes_Catalog.*` | GPL-3.0 (configs are data) | Failure modes and propagation: seed data for FMECA |
| `sim/docs/PROCEDURE_SCHEMA.md` + `smo_common/procedures/schema.py` | GPL-3.0 | Canonical "tagged step list" procedure dialect run by the MCS `ProcedureRunner` |
| `design/packages/spacecdf-common/.../physics/` | MIT | Phase 0/A analytic models: orbit, power, thermal balance, AOCS sizing, link budget (ITU-R P.676/P.618), radiation screening, structure mass + launch loads, propulsion, payload sizing, **disposal** (NRLMSIS 2.1 global-mean density table, NOAA cycle-25 F10.7, CanX-7-calibrated drag sail, ISED 2026 rules), debris compliance, re-entry casualty |
| `design/.../services/*_closure.py`, exporters | MIT | Mass properties → torques → wheel sizing, FMECA, V&V items/RTM/VCD, ReqIF, SysML v2, Capella, ECSS-E-TM-10-25 |
| `design/docs/assets/figures/oer_style.py` | MIT | Book figure style (Okabe–Ito palette, fonts, `save()`) |
| `books/O1-.../numbers.json`, `NUMBER_LOG.md` | CC BY 4.0 | Second authoritative source of EOSAT-1 numbers |
| `orrery/`, `satlink-rx/` | separate repos | Both folders sit in the owner's working copy at the repository root (seen in the review of 15 December 2026) and are ignored by git (`.gitignore`), so a fresh clone does not hold them. The coordination points below were written from `books/README.md` only and the two interfaces are still unverified |
| `tools/` | MIT | Built (Dec 2026, P1 scope; each README lists what is not yet built): `c2o_core` and T1 to T20 of the summary table, the five later tools specified in `tools/specs/` (`pcb` T21, `harness` T22, `fsw_sil` T23, `gnc_lab` T24, `mfg` T25), the web host `c2o_web` and the mission packages in `tools/missions/`. Run one suite at a time: `python3 -m pytest tools/<name>/tests -q` |

Boundary with SpaceCDF: SpaceCDF owns Phase 0/A (concept budgets, closures, document generation,
handoffs, per R1). The tools own Phase B–D depth: detailed analysis, verification evidence and AIT.
A tool never re-implements a SpaceCDF Phase 0/A model; where one exists (disposal, ITU-R
propagation losses, re-entry casualty), the tool imports it from `spacecdf-common` (MIT to MIT is
allowed) and adds depth around it. Each tool has one test that runs its Phase B model at the
SpaceCDF Phase A limiting case and checks the two agree.

---

## 1. Principles

1. **Small packages.** One package per tool at `tools/<name>/` with `pyproject.toml`, `README.md`,
   `src/c2o_<name>/`, `tests/`, `benchmarks/`, `examples/eosat1/`, `i18n/{en,fr}.yaml`. Python
   ≥ 3.11. Runtime dependencies limited to the standard library, `numpy`, `scipy`, `matplotlib`,
   `pyyaml` and `sgp4` (BSD/MIT/PSF), the same set the volumes' `analysis/` scripts may use, plus
   `c2o_core`. Anything heavier is an optional extra (`pip install c2o-thermnet[viewfactor]`).
2. **CLI first.** Entry point `c2o-<name>` with sub-commands. Every sub-command takes
   `--input case.yaml`, `--eosat1 [PATH]` (default `sim/configs/eosat1`), `--out DIR`,
   `--format md|json|yaml`, `--lang en|fr`, `--plot`. The same functions are importable so a
   volume's `analysis/` script can call them. Exit status is non-zero when a margin check fails,
   so CI can own a closure claim (the pattern of `sim/tools/power_budget.py`).
3. **YAML inputs, versioned.** Every input file starts with `schema: c2o.<tool>.<case>/<n>` (the
   `c2o.geometry/1` convention already in `geometry.yaml`). Unknown keys are errors. A case file
   can pull EOSAT-1 values by reference: `mass: {eosat1: aocs.mass_properties.mass_kg}`.
4. **EOSAT-1 read-only.** A shared reader (`c2o_core.eosat1`) loads `sim/configs/eosat1/` and
   O1 `numbers.json`; it never writes there. Every value it returns carries provenance (file, key
   path, git blob hash). Values EOSAT-1 does not define come from a volume's
   `EOSAT1_EXTENSIONS.md` via an overlay YAML that the reader merges and labels `[EXTENSION]`.
5. **SI throughout.** Internally every quantity is a float in base SI (m, kg, s, K, W, J, rad,
   Pa). Input may carry units as strings (`"513 km"`, `"-15 degC"`, `"6.8 grms"` is refused: g
   is converted explicitly by the caller); `c2o_core.units` converts at the boundary and output
   tables state units in every column header. Decibel quantities are named `*_db`, `*_dbw`,
   `*_dbi`. Temperatures are K internally and printed in °C where the books do.
6. **Validated against open benchmarks.** Each tool reproduces at least one published open case
   per method in `benchmarks/<case>.yaml` (inputs, expected value, tolerance, full citation, URL,
   date checked) run by `pytest`. `c2o-<name> validate --report md` prints the table the owning
   volume puts in its validation appendix. A method without a passing benchmark is labelled
   "engineering estimate" in its output and may not be used to close a verification item.
7. **Independent second route.** Matching the drafting brief §4, each computed number has a
   second check in the tests: limiting case, closed form against numerical, or an external open
   tool. Cross-checks against the GPL simulator are done by running `sim/` tools as separate
   programs on the same EOSAT-1 config and comparing printed results.
8. **Licence boundary.** C2O tools are MIT. In-process dependencies must be MIT, BSD, ISC,
   Apache-2.0 or PSF. LGPL libraries (IRBEM, Verilator) are optional extras, dynamically loaded,
   never copied into `tools/`. GPL programs (CalculiX, Code_Aster, Gmsh, GHDL, GNU Radio, NEC2,
   openEMS, and `sim/` itself) are only run as external executables that exchange files or HTTP;
   none of their source is vendored and no MIT module imports `sim/` Python code. Data with
   restrictive terms (NRLMSIS 2.x non-commercial clause, ORDEM and MASTER usage agreements) is
   never redistributed; the tool reads the user's own output file from those programs.
9. **No network at run time.** Every table a tool needs (density table, IGRF coefficients,
   solar-cycle prediction, AE8/AP8 orbit-averaged spectra for the EOSAT-1 orbit, material
   properties) is shipped in `c2o_core/data/` or the tool's own `data/` with its source, licence
   and SHA-256 in `data/MANIFEST.yaml`. Refreshing a table is a separate, explicit developer
   command (`c2o-core data refresh <name>`) that is never called by a tool.
10. **Bilingual-ready.** User-facing strings go through `c2o_core.i18n.t("key", **kw)` with
    catalogues in `i18n/en.yaml` and `i18n/fr.yaml` (French catalogues may lag; a missing key
    falls back to English and is counted by `c2o-core i18n status`, mirroring
    `python3 -m tools.i18n status` in `sim/` and `design/`). Identifiers, YAML keys and CLI flags
    stay English.
11. **Book-ready output.** Every run can emit a `NUMBERS.md` row set (value, unit, tool + version,
    inputs hash, date, check) so a volume pastes or links it, and figures use the series style
    (`c2o_core.plotting`, a copy of the MIT `oer_style.py` palette and fonts) with file names in the
    series pattern `fig_<vol>_<ch>_<n>_<slug>.png`.
12. **Deterministic.** No hidden random seeds; Monte Carlo runs take `--seed` and record it.

---

## 2. Shared core: `tools/c2o_core`

Priority **P1**, effort **M**. Every other tool depends on it. Proposed API (signatures are the
contract; names may be refined at build time).

### 2.1 `c2o_core.units` and `c2o_core.constants`

```python
Q = float                                     # all quantities are SI floats
parse(text: str | float, dim: str) -> float   # "513 km" -> 513000.0 ; dim checks ("length")
to(value: float, unit: str) -> float          # SI -> display unit ("degC", "km", "dBW", "g")
db(x: float) -> float; undb(x_db: float) -> float
g0 = 9.80665                                  # m/s^2 (exact, CGPM)
# constants module: MU_EARTH, R_EARTH_EQ (WGS-84), J2, J3, OMEGA_EARTH, AU, SIGMA_SB,
# K_BOLTZMANN, C_LIGHT, SOLAR_CONSTANT_1AU (1361 W/m^2), each with a source string;
# values identical to those in sim/ and SpaceCDF (a test asserts this by parsing their files).
```

### 2.2 `c2o_core.eosat1` (read-only EOSAT-1 loader)

```python
cfg = load(root="sim/configs/eosat1", numbers="books/O1-.../numbers.json",
           extensions: list[Path] = ()) -> Eosat1Config
cfg.get("subsystems/eps.yaml:battery.capacity_wh") -> Value(v=360000.0, unit="J",
        raw=100.0, raw_unit="Wh", source=Provenance(file, key, blob_sha), tag="config")
cfg.orbit -> OrbitSpec(tle1, tle2, epoch, alt_mean_m, inc_rad, ltan_h, stations=[...])
cfg.mass_properties -> MassProps(mass_kg, inertia_kgm2 (3x3), cg_m)
cfg.geometry -> Geometry(bus_size_m, panels, wings, antennas, thrusters, payload, trackers)
cfg.eps -> EpsSpec(battery, array_losses, panels, loads)      # typed views over eps.yaml
cfg.tcs_network -> ThermalNetworkSpec(nodes, surfaces, conductors, heaters)
cfg.prop, cfg.ttc, cfg.payload, cfg.aocs
cfg.check_consistency() -> list[Finding]   # e.g. payload swath 240 km ruling vs 273 km geometry
cfg.extension(key) -> Value(tag="[EXTENSION]", source=<volume EOSAT1_EXTENSIONS overlay>)
```

Rules: never writes; refuses keys it does not know (so a renamed config key fails loudly);
unit conversions follow the key suffix convention already used in the configs (`_km`, `_deg`,
`_wh`, `_w`, `_m2`, `_c`).

### 2.3 `c2o_core.orbit` (geometry helpers)

```python
period(a_m) ; mean_motion(a_m) ; circular_speed(r_m) ; ground_speed(alt_m)
sso_inclination(a_m, e=0.0) -> rad                  # J2 node rate = 360 deg / 365.2422 d
raan_rate(a_m, e, i_rad) -> rad/s                   # J2 secular
sun_vector_eci(t_utc) -> unit vector                # low-precision solar ephemeris
beta_angle(raan_rad, i_rad, t_utc) -> rad           # beta = asin(s . h_hat)
beta_series(orbit: OrbitSpec, start, days, step) -> array   # LTAN-driven, year sweep
eclipse_fraction(alt_m, beta_rad, model="cylindrical"|"conical") -> float
eclipse_duration(alt_m, beta_rad) -> s
earth_angular_radius(alt_m) -> rad
albedo_view_factor_plate(cos_theta, h_ratio) -> float      # same closed form as the sim
propagate_sgp4(tle1, tle2, times) -> (r_eci, v_eci)        # wraps sgp4 (MIT)
```

Cylindrical eclipse fraction used for hand checks:

$$f_e=\frac{1}{\pi}\arccos\left(\frac{\sqrt{h^2+2R_E h}}{(R_E+h)\cos\beta}\right),\quad |\beta|<\beta^*$$

At h = 513 km this gives 0.367 (β = 20.8°) and 0.354 (β = 31.2°); `sim/tools/power_budget.py`
reports 0.372 and 0.351 with the conical model on the propagated orbit. The core test asserts
agreement within 0.01 and documents the difference (penumbra and altitude variation).

### 2.4 Other core modules

| Module | API (summary) |
|---|---|
| `c2o_core.casefile` | `load_case(path, schema) -> dict` (schema check, `eosat1:` references resolved, units parsed); `dump_result(obj, fmt)` |
| `c2o_core.margins` | `mos(allowable, applied, fos=1.0) -> float` (MoS = allowable/(FoS·applied) − 1); `margin_pct(capability, demand)`; `MarginPolicy` loaded from YAML (ECSS / NASA / project), phase-dependent |
| `c2o_core.numbers` | `NumberRow(value, unit, label, tool, version, inputs_sha, check, kind=calculated/estimated/assumed)`; `write_numbers_md(rows, path)` |
| `c2o_core.bench` | `Benchmark.from_yaml()`, `run(case_fn) -> BenchResult`, `report(results, fmt="md")` for validation appendices |
| `c2o_core.plotting` | `apply_style()`, `COLORS`, `save(fig, name, lang)`; matches `oer_style.py`; bilingual axis labels via `i18n` |
| `c2o_core.i18n` | `t(key, lang=None, **kw)`, `status()` |
| `c2o_core.external` | `run_external(cmd, inputs: dict[path, text], timeout) -> RunResult` for GPL programs; records program version in provenance; never shells out implicitly |
| `c2o_core.data` | `table(name) -> ndarray` with manifest/sha check |

---

## 3. The tool list

Volumes have no `PLAN.md` yet (2026-12-01), so chapter topics below are the expected ones; each
volume's `TOOLS.md` replaces them with chapter numbers. Effort: **S** ≈ 1 week, **M** ≈ 2–4 weeks,
**L** > 4 weeks, for one developer or agent including tests and benchmarks. Priority: **P1** needed
by the priority volumes (D2, S1, S2, S3, S4, V1) before drafting their worked examples;
**P2** needed during drafting of the other volumes; **P3** later or optional.

### Summary table

| # | Package | Owner volume (also used by) | Purpose | Effort | Priority |
|---|---|---|---|---|---|
| T0 | `c2o_core` | all | units, EOSAT-1 loader, orbit geometry, margins, plotting, benchmarks | M | P1 |
| T1 | `se_trace` | D2 (V1, D4, all) | requirements, traceability, margin tracker, VCD and test matrix | M | P1 |
| T2 | `review_pack` | D2 (V1) | review data-pack generator from T1 + tool results | S | P2 |
| T3 | `struct` | S1 (V1, V2) | quasi-static loads, MoS, beams, plates, bolted joints, modal estimate, sine/random response, Miles | M | P1 |
| T4 | `fe_bridge` | S1 (S2) | scripted open FE route: Gmsh → CalculiX or Code_Aster → results back | L | P2 |
| T5 | `testlevels` | V1 (S1, S2, V2, S8) | GEVS/ECSS sine, random, shock, acoustic, TVAC levels, margins, durations | M | P1 |
| T6 | `thermnet` | S2 (V1, S3, S6) | lumped network solver, orbit heat loads, view factors, heater sizing, TVAC prediction | L | P1 |
| T7 | `powerbal` | S3 (S2, D2) | array sizing, orbit energy balance, battery cycling, EOL | M | P1 |
| T8 | `adcsbud` | S4 (S5, P1) | disturbance torques, momentum and actuator sizing, pointing error budget | M | P1 |
| T9 | `dvbud` | S5 (L2, V2) | ΔV and propellant budgets, deorbit and drag-sail sizing, GMAT/Orekit cross-check | M | P2 |
| T10 | `radenv` | D3 (S6, S3, D4, P1) | orbit-average trapped/solar spectra, dose-depth, SEE rate approach, displacement damage | L | P2 |
| T11 | `orbenv` | D3 (L2, S5, S2) | density, atomic-oxygen fluence and erosion, drag lifetime (via SpaceCDF), plasma notes | M | P2 |
| T12 | `mmod` | D3 (L2, S1) | meteoroid and debris flux, impact probability, ORDEM/MASTER output import | M | P2 |
| T13 | `dependability` | D4 (all S-volumes) | FMECA worksheet, RBD, parts count, derating checks | M | P2 |
| T14 | `sclink` | S8 (P2, O2) | spacecraft-side link budget, antenna patterns, coordinates with sim rfsim and satlink-rx | M | P2 |
| T15 | `optpay` | P1 (S4, S6) | GSD, swath, SNR, MTF budget, data rate | M | P2 |
| T16 | `ait_kit` | V1 (D2, O1, S-volumes) | procedure and test-report templates driven by the sim MCS as EGSE; test logs to VCD | L | P1 (core), P2 (full) |
| T17 | `fpga_flow` | S6 | wrappers for Yosys/nextpnr/GHDL/Verilator; SEU mitigation and scrubbing budget | M | P3 |
| T18 | `fsw_kit` | S7 | schedulability, TM/TC dictionary diff (sim catalogue vs F′), PUS service coverage | M | P3 |
| T19 | `launch_if` | V2 (S1, L1) | dispenser interface compliance (envelope, mass, CoM, rails, inhibits), EEE/BOM procurement sheet | S | P2 |
| T20 | `compliance` | L2 (L1, D3) | debris-mitigation compliance report (lifetime, casualty, flux) over SpaceCDF and T11/T12 | S | P3 |
| T21 | `pcb` | S6 (S3, D4) | board stack-up, impedance, trace current, power tree, board thermal, part derating, netlist and KiCad export (`specs/T21_pcb.md`) | M | built |
| T22 | `harness` | S3 (D4, V1) | wire harness, electrical ICD, gauge and derating, grounding and shield checks, AIT harness tests (`specs/T22_harness.md`) | M | built |
| T23 | `fsw_sil` | S7 | flight software in the loop with the EOSAT-1 simulator (`specs/T23_fsw_sil.md`) | M | built |
| T24 | `gnc_lab` | S4 (S5) | attitude and orbit determination and control software, design and test (`specs/T24_gnc_lab.md`) | M | built |
| T25 | `mfg` | V2 (D2, D4) | BOM, cost, schedule, procurement, travellers, as-built and hand-over (`specs/T25_mfg.md`) | M | built |
| - | `c2o_web` | all | web host that runs the tools and serves the mission packages | M | built |

P2 (RF payloads) uses T14 with a receiver-sensitivity and detection-probability module rather than
a separate package; L1 uses T19 and T20 reports as filing evidence (export classification is a
document exercise and needs no tool).

Additions of 15 December 2026 (GenCube review; details in each README):

- `c2o_core.parts` is an optional bridge to the GenCube core (`gencube.core`): part records,
  backbone profiles and mission files, read through the reference forms `{part: ...}`,
  `{profile: ...}`, `{mission: ...}` and `{config: ...}` beside `{eosat1: ...}`. C2O runs unchanged
  when GenCube is not installed.
- `compliance`, `launch_if` and `mfg` print one shared legal notice in every output (the content is
  no legal advice and must be checked with the authority concerned).
- `launch_if` holds the J-SSOD W6U limits of JX-ESPC-101133-E clause 2.1.5 (10.2 kg at 340.5 mm,
  10.8 kg at 366.0 mm) and rows for 1U to 3U; `thermnet` flags a board-to-structure conductance
  above the measured range; `harness` carries I2C, UART and SPI signal types and fixed pin tables.
- A second, buildable example built with GenCube is planned.

---

### T1 `se_trace`: requirements, traceability, margins, VCD

- **Volumes and chapters.** D2 (requirements engineering, technical budgets and margin policy,
  verification planning, reviews); V1 (verification control document, test matrix, closure);
  D4 (PA requirements traceability); every S-volume's "how it is verified" sections.
- **Purpose.** Keep requirements, their allocation, their verification method and their closure
  evidence in plain YAML in Git, and track technical budget margins against a phase-dependent
  policy.
- **Inputs.** `requirements/*.yaml` (id, text, parent, allocation, verification method
  T/A/R/I, level, acceptance criterion, status, evidence links); `budgets/*.yaml`
  (mass/power/data/link/ΔV/pointing items with current best estimate, maturity class, allocated
  value); margin policy YAML; tool result files (any `c2o-<tool> --format json`) as evidence.
- **Outputs.** Trace matrix (parent ↔ child ↔ verification), VCD (ECSS-E-ST-10-02C Rev.1 DRD
  content), test matrix (requirement × test × model), margin report with trend, orphan/widow
  checks, ReqIF and StrictDoc `.sdoc` export (R1 X7), import from SpaceCDF's RTM/VCD export.
- **Method.** Graph checks (every requirement traced up, verified once, no cycles); margin
  $M = (A - \mathrm{CBE}\cdot(1+c))/A$ with maturity contingency $c$ from the policy table
  (ECSS-E-ST-10C system margins or NASA policy, selected by flag); evidence status derived from
  the referenced tool result and its pass/fail flag.
- **External tools.** StrictDoc (Apache-2.0, 0.32.4) for HTML/PDF rendering and ReqIF;
  `reqif` (Apache-2.0) already in SpaceCDF.
- **Validation.** No numerical benchmark. Checks: round trip through StrictDoc parsing; ECSS-E-ST-10-02C
  Rev.1 and ECSS-E-ST-10-06C DRD fields present; reproduce the SpaceCDF VCD for the EOSAT-1
  template study (consistency test).
- **Effort / priority.** M / P1.

### T2 `review_pack`: review data-pack generator

- **Volumes.** D2 (SRR/PDR/CDR/QR/AR content), V1 (TRR, test review boards).
- **Purpose.** Build a review data pack (Markdown → PDF/HTML) from T1 trace and margins, the
  latest tool results with provenance, open NCRs/RFDs and risks, and an RID template.
- **Inputs.** Review type, baseline tag, T1 repository, result directory. **Outputs.** Pack with
  entry-criteria checklist (ECSS-M-ST-10C review objectives), RID sheet (CSV), stale-result list
  (results whose input hash no longer matches config).
- **Method.** Templating (Jinja2, BSD) only. Coordinates with SpaceCDF's document register (R1 N4)
  rather than duplicating its docx builders.
- **Validation.** Schema tests; regenerated pack is byte-identical for an unchanged baseline.
- **Effort / priority.** S / P2.

### T3 `struct`: structural hand analysis, loads and random vibration

- **Volumes and chapters.** S1 (load cases and factors, quasi-static design, beams and panels,
  bolted joints, stiffness and first-mode requirements, sine and random response, margins); V1
  (test-predictions, notching); V2 (launcher load factors).
- **Purpose.** All hand methods an S1 engineer runs before and alongside FE.
- **Sub-commands and methods.**
  - `loads`: limit load from quasi-static factors (launcher user's manual or dispenser
    specification as input) combined axial/lateral, design load $= \mathrm{FoS}\cdot$limit with
    factors from NASA-STD-5001 or ECSS-E-ST-32-10C Rev.2 (selectable table),
    $\mathrm{MoS}=\sigma_{allow}/(\mathrm{FoS}\cdot\sigma)-1$ for yield and ultimate.
  - `beam`: Euler–Bernoulli bending, shear and deflection for rails and brackets; Euler and
    Johnson column buckling for rails.
  - `plate`: Navier/Lévy solutions and Leissa frequency coefficients for rectangular panels,
    $f_{mn}=\frac{\pi}{2}\left[\left(\frac{m}{a}\right)^2+\left(\frac{n}{b}\right)^2\right]\sqrt{\frac{D}{\rho h}}$
    (simply supported), $D = E h^3/(12(1-\nu^2))$; sandwich-panel equivalent stiffness.
  - `joint`: preload from torque ($F = T/(K d)$ with nut factor scatter), joint stiffness
    diagram, separation and gapping margins, thread shear, thermal preload change, per
    NASA-STD-5020B and ECSS-E-HB-32-23A Rev.1.
  - `modal`: Rayleigh and Dunkerley estimates of first frequency for the stacked 6U, with the
    first-mode requirement read from the dispenser specification.
  - `random`: Miles' equation $G_{rms}=\sqrt{\frac{\pi}{2} f_n Q\, W(f_n)}$ for SDOF, cross-checked
    by direct integration $\int |H(f)|^2 W(f)\,df$; 3σ load factor; RMS from a PSD table
    (log-log integration).
  - `sine`: SDOF transmissibility and response to sine sweep levels; notching against a
    force or acceleration limit.
- **Inputs.** Case YAML (geometry, materials from `data/materials.yaml` with source per row,
  load specification), EOSAT-1 mass properties and envelope from `c2o_core.eosat1`; structural
  values EOSAT-1 lacks (first frequency target, rail material, panel layup) as S1 extensions.
- **External tools.** None at run time (hand methods); T4 provides the FE cross-check.
- **Validation benchmarks.** Leissa, *Vibration of Plates*, NASA SP-160 (1969): plate frequency
  parameters (V). Barrett, *Fastener Design Manual*, NASA RP-1228 (1990): preload and joint
  calculations (V). NASA-STD-5020B (2021) and NASA-STD-5001 (2014, changed 2022) factor tables
  (V). ECSS-E-HB-32-23A Rev.1 (2023) worked joint examples (V, handbook confirmed; example numbers
  to be extracted). Miles route checked against numerical PSD integration (independent route) and
  the FEMCI/NASA-HDBK-7005 statement of the method (C).
- **Effort / priority.** M / P1.

### T4 `fe_bridge`: scripted open FE route

- **Volumes.** S1 (FE modelling and correlation chapter, modal survey), S2 (thermo-elastic, later).
- **Purpose.** Reproducible scripted FE runs that students can open in FreeCAD FEM: parametric
  geometry (CubeSat rails, panels, brackets, or STEP from SpaceCDF's CadQuery generator, R1 X3) →
  mesh → solver deck → run → parse frequencies, effective masses, stresses → MoS table → compare
  with T3 hand estimates.
- **Inputs.** Case YAML (geometry or STEP path, materials, boundary conditions, load cases or
  modal request). **Outputs.** Solver deck, results YAML, MoS and frequency tables, figures.
- **Method.** Linear static, modal (Lanczos in the solver), base-excitation frequency response
  for sine/random with modal damping. The tool writes text decks and reads text/`.frd`/`.med`
  results; it does not link solver libraries.
- **External tools (all run as external programs).** Gmsh 4.15 (GPL-2.0-or-later) for meshing;
  CalculiX `ccx` 2.24 (GPL-2.0) as the default solver; Code_Aster (GPL-3.0, French-language
  documentation, an asset for bilingual capstones) as the alternative; pyNastran 1.4.1
  (BSD-3-style, no solver) as an optional extra to read/write Nastran decks for teams moving to
  commercial codes; FreeCAD 1.1 (LGPL-2.1+) as the interactive front end (R1).
- **Validation benchmarks.** Leissa NASA SP-160 plate frequencies (V); cantilever beam closed form;
  T3 Rayleigh estimate of the 6U structure; CalculiX's distributed test-suite cases (results only,
  not vendored) and the Code_Aster validation manual cases (C: specific case IDs to choose).
- **Effort / priority.** L / P2. S1 can draft with T3 first; T4 is needed by the FE chapter.

### T5 `testlevels`: environmental test levels and margins

- **Volumes and chapters.** V1 (test philosophy, qualification/acceptance/proto-flight, test
  specifications, durations, tolerances), S1 (vibration and shock tests), S2 (thermal vacuum and
  thermal balance), V2 (launcher-derived levels), S8 (EMC test levels, later).
- **Purpose.** One source of test levels shared by S1, S2 and V1, so the three volumes cannot
  disagree about EOSAT-1's qualification or acceptance numbers.
- **Inputs.** Model philosophy (QM/FM, PFM, acceptance), level source (GEVS, ECSS-E-ST-10-03C Rev.1,
  launcher or dispenser specification supplied as a YAML table by the user), unit vs system level,
  mass for GEVS mass attenuation, operating temperature range from `tcs.yaml` limits.
- **Outputs.** Sine sweep tables, random PSD tables with G_rms, shock response spectrum, acoustic
  spectra, TVAC profile (cycles, plateau temperatures, dwell, rates) with qualification and
  acceptance margins, test tolerances, durations, and a test-spec section for T16.
- **Method.** PSD derivation by margin in dB (qualification = acceptance + margin), log-log PSD
  integration for G_rms, mass-attenuated PSD where the standard allows it, temperature margins
  added to predicted extremes from T6, number of thermal cycles per standard. Level tables are
  data files, each row with its source clause; the code holds no levels.
- **External tools.** None.
- **Validation benchmarks.** GSFC-STD-7000 GEVS (document date 2021-04-28, revision letter to
  confirm as "B"): reproduce the G_rms values printed beside its random tables (V for document,
  values to extract). NASA-STD-7001 *Payload Vibroacoustic Test Criteria* (2026-07-14) (V).
  ECSS-E-ST-10-03C Rev.1 *Testing* and ECSS-E-HB-10-03A *Testing guidelines* (2022) (V).
  ECSS-E-HB-32-25A *Mechanical shock design and verification* (2015) (V). NASA-STD-7003 pyroshock
  (C, page access refused). NASA LSP-REQ-317.01 and the CubeSat Design Specification for dispenser
  levels (C).
- **Effort / priority.** M / P1.

### T6 `thermnet`: thermal network solver, orbit heat loads, view factors, heaters

- **Volumes and chapters.** S2 (thermal environment and orbital heating, surface properties,
  view factors, network modelling, steady and transient analysis, hot and cold cases, heater and
  thermostat sizing, TVAC and thermal balance correlation); V1 (TVAC prediction); S3 (battery
  temperature); S6 (OBC hot spot, building on `docs/plan_2026-11/OBC_THERMAL_ANALYSIS.md`).
- **Purpose.** A design-grade lumped-parameter tool that reads the *same* network description as
  the simulator, so the book's hot/cold cases and the flying sim agree, and extends it with
  design features the sim does not need (case management, view-factor computation, heater sizing,
  correlation).
- **Inputs.** `tcs.yaml` `network:` block via `c2o_core.eosat1` (nodes, surfaces, conductors) or a
  case-specific network in the same schema; environment case (β, attitude, solar constant
  1322–1414 W/m², albedo and OLR ranges); dissipation profile per mode from `eps.yaml` loads;
  heater definitions.
- **Outputs.** Orbit-periodic temperatures per node, hot/cold case extremes with margins against
  limits (acceptance and qualification ranges per ECSS-E-ST-31C), heater duty and power, a
  sensitivity table (α, ε, G ±20 %), figures, ESATAN-style node/conductor export (R1 X8).
- **Method.** Node equation (the sim's form, implemented independently from the published design
  note):
  $$C_i\frac{dT_i}{dt}=Q_{ext,i}+P_i+\sum_j G_{ij}(T_j-T_i)+\sum_j R_{ij}\sigma(T_j^4-T_i^4)-\sum_s\varepsilon_s A_s\sigma T_i^4$$
  External loads $Q_{sun}=\alpha A S\cos\theta$, $Q_{alb}=\alpha A S\,a\,F_{alb}$,
  $Q_{IR}=\varepsilon A\, q_{OLR} F_E$ with the plate Earth view factor; steady state by Newton on
  the radiative system, transient by implicit (backward Euler or BDF via `scipy.integrate`) with
  the sim's explicit scheme kept as a cross-check; view factors by closed forms for standard
  configurations, by contour/Monte Carlo ray casting for the 6U with deployed wings (optional
  `pyviewfactor`, MIT, 1.1.1); heater sizing $P_h = \max_t[\sum \text{losses} - Q_{in}]$ over the
  cold case with thermostat hysteresis simulation.
- **External tools.** `pyviewfactor` (MIT, optional). No GPL code.
- **Validation benchmarks.** Howell, *A Catalog of Radiation Heat Transfer Configuration Factors*
  (thermalradiation.net) for parallel, perpendicular and disc configurations (V). ECSS-E-HB-31-01
  Part 1A *View factors* (2011) (V). Anderson, Justus & Batts, NASA/TM-2001-211221 (2001), albedo
  and OLR design ranges (V). Two-node analytic transient (closed form). SATMO open six-node CubeSat
  model, arXiv 2512.07896 (R1, V): reproduce its published case. Meijering 2024 TU Delft MSc
  (FUNcube-1 flight data, R1, V). Consistency: run `sim/` thermal harness as an external program
  on the same config and agree within 0.5 K orbit-average per node.
- **Effort / priority.** L / P1 (steady/transient solver, heat loads and heater sizing first;
  ray-cast view factors and correlation in a second increment).

### T7 `powerbal`: array sizing, energy balance, battery cycling

- **Volumes and chapters.** S3 (power budget by mode, solar array design and degradation,
  battery sizing and DoD, PCDU/bus architecture, energy balance over the year, EOL); S2
  (dissipation); D2 (power budget as a technical budget).
- **Purpose.** Design what-ifs that `sim/tools/power_budget.py` (which verifies the flying
  configuration) does not do: alternative areas, cell types, battery packs, attitude laws, BOL
  vs EOL, radiation-degraded cells from T10.
- **Inputs.** `eps.yaml` loss stack, panels, battery and loads via the loader; mode timeline
  (case YAML or derived from planner standard plans read as data); orbit and β series from
  `c2o_core.orbit`; optional radiation fluence from T10.
- **Outputs.** Orbit-average and peak generation by β, energy balance per orbit, battery SoC and
  DoD over orbits and over the year, required array area for a margin, battery cycle count and
  DoD versus life, margin flags.
- **Method.** $P_{SA}=K\,A\,\cos\theta_{inc}$ with $K = S\,\eta\,I_d\,[1+\gamma(T-T_{ref})]\,\eta_{MPPT}\eta_{harn}\,L_{age}$
  (the config's stack); sizing $P_{SA}=\frac{P_e T_e/X_e + P_d T_d/X_d}{T_d}$ (direct-energy-transfer
  and MPPT efficiency factors as inputs); battery $C = P_e T_e/(\mathrm{DoD}\,\eta_{dis}\,n)$;
  time-stepped SoC with linear OCV, internal resistance and CV taper as in `eps.yaml`; radiation
  degradation via equivalent 1 MeV electron fluence (from T10) and remaining-factor curves.
- **External tools.** PyBaMM (BSD-3, 26.11) as an optional extra for electrochemical battery
  ageing studies; not required for the book's main examples.
- **Validation benchmarks.** Tada et al., *Solar Cell Radiation Handbook*, JPL Publication 82-69
  (1982) for the fluence method (V). ECSS-E-ST-20-08C Rev.2 photovoltaic assemblies (V) and
  ECSS-E-HB-20-02A Li-ion battery testing (V). Consistency: reproduce `power_budget.py`'s
  45.1 W EOL orbit-average generation at β = −31.2° and the 1.57× closure ratio within 2 %, by
  running it as an external program.
- **Effort / priority.** M / P1.

### T8 `adcsbud`: disturbances, momentum, actuators, pointing budget

- **Volumes and chapters.** S4 (disturbance environment, momentum management, actuator sizing,
  sensor selection, pointing error budgets, control performance); S5 (thruster offsets); P1
  (pointing and stability needed by the imager).
- **Purpose.** Hand and statistical ADCS budgets for EOSAT-1, with a numerical cross-check route.
- **Inputs.** Mass properties, geometry, disturbance parameters (`aocs.yaml`: residual dipole,
  drag area, cp–cg offset, SRP area, Cd, Cr), wheel and MTQ parameters, orbit, density from T11;
  pointing error contributor list (case YAML).
- **Outputs.** Disturbance torques by source along the orbit (peak, RMS, secular), momentum
  accumulation per orbit, wheel capacity margin and desaturation interval, MTQ dipole needed,
  slew time vs torque, pointing error budget (APE, RPE, KE, PDE per window) with statistical
  summation, figures.
- **Method.** Gravity gradient $T_{gg}=\frac{3\mu}{R^3}|I_z-I_y|\sin 2\theta$; magnetic
  $T_m = D\,B$ with a dipole field ($B \approx B_0 (R_E/R)^3\sqrt{1+3\sin^2\lambda}$) and an
  optional IGRF table; aerodynamic $T_a=\tfrac12\rho v^2 C_d A\,(c_p-c_g)$; SRP
  $T_{s}=\frac{S}{c}A_s(1+q)(c_{ps}-c_g)\cos i$; momentum $H = \int T\,dt$ over an orbit;
  slew $t=2\sqrt{\theta I/T}$ (bang-bang); pointing budget per the ESA pointing error engineering
  framework: classify contributors (bias, random, periodic), combine per error index and window,
  compare against requirement with stated confidence level.
- **External tools.** Basilisk (ISC, `bsk` 2.12.2) as the independent numerical route: a
  generated Basilisk scenario with the same inertia, disturbances and wheels, run when installed,
  results compared in tests. Basilisk is already earmarked for the sim side by R1.
- **Validation benchmarks.** NASA SP-8018 *Spacecraft Magnetic Torques* (1969) (V) and NASA
  SP-8024 *Spacecraft Gravitational Torques* (1969) (V) for the torque models. ECSS-E-ST-60-10C
  *Control performance* (V) and ECSS-E-HB-60-10A *Control performance guidelines* (2010) (V) for
  error indices and summation. ESA *Pointing Error Engineering Handbook* ESSB-HB-E-003 (C).
  Consistency: wheel momentum growth over one orbit against the sim AOCS model on the same config.
- **Effort / priority.** M / P1.

### T9 `dvbud`: ΔV, propellant, deorbit and drag-sail sizing

- **Volumes and chapters.** S5 (orbit maintenance, collision avoidance allocation, disposal,
  propulsion sizing, orbit determination accuracy needs); L2 (disposal options); V2 (injection
  dispersion correction).
- **Purpose.** A manoeuvre-by-manoeuvre ΔV budget with propellant, tank and pressure blow-down,
  plus disposal options (propulsive, drag sail, natural decay) compared on one table.
- **Inputs.** `prop.yaml` (LMP-103S/ADN, 0.400 kg, BOL/EOL Isp 220/196 s, 0.33 N, blow-down
  22 → 9.33 bar), mass from loader, manoeuvre list (case YAML), orbit; drag area cases.
- **Outputs.** ΔV per manoeuvre and total with margin, propellant per manoeuvre with blow-down
  Isp, remaining ΔV capability, burn durations and finite-burn loss estimate, disposal option
  table (time to re-entry, ΔV, mass), sail area for a target lifetime.
- **Method.** Tsiolkovsky with per-burn Isp $\Delta m = m_0(1-e^{-\Delta v/(g_0 I_{sp})})$; Hohmann
  and small-ΔV circular adjustments; drag make-up ΔV from decay rate
  $\Delta v_{yr}=\pi\,(C_dA/m)\,\rho\,a\,v\,N_{rev}$; deorbit perigee-lowering ΔV; sail sizing by
  inverting the lifetime model; disposal lifetime by importing SpaceCDF's
  `physics.disposal.decay_lifetime_years` (MIT) so both tools give the same answer.
- **External tools.** Orekit via `orekit-jpype` (Apache-2.0, 13.1.9.0, needs a JVM) or GMAT
  R2025a (Apache-2.0, script export) as optional cross-check routes, per R1.
- **Validation benchmarks.** Analytic Tsiolkovsky/Hohmann limiting cases; SpaceCDF disposal model
  calibration case (CanX-7 drag-sail re-entry as recorded in `disposal.py`; primary source C);
  GMAT or Orekit propagation of the same decay case (independent route).
- **Effort / priority.** M / P2.

### T10 `radenv`: radiation environment, dose-depth, SEE rate approach

- **Volumes and chapters.** D3 (trapped belts, solar particles, GCR, dose-depth curves, SEE,
  displacement damage, margins); S6 (part selection, SEE mitigation); S3 (cell degradation);
  D4 (radiation hardness assurance); P1 (detector damage).
- **Purpose.** Orbit-averaged EOSAT-1 spectra and a dose-depth curve behind solid-sphere aluminium,
  plus an SEE-rate method students can apply to a datasheet cross-section curve.
- **Inputs.** Orbit (from loader), mission duration, solar-cycle phase; part SEE data
  (Weibull parameters or LET-threshold/saturation cross-section) as case YAML; shielding depths.
- **Outputs.** Orbit-averaged integral and differential trapped proton/electron spectra, solar
  proton fluence for a confidence level, dose-depth curve (Si) for solid sphere, slab and
  sector-shielding sums, TID at stated depth with ECSS margin factor, SEE rate estimate per device,
  equivalent 1 MeV electron fluence for T7.
- **Method.** Orbit sampling (SGP4) → B, L coordinates → AE8/AP8 min/max flux maps → orbit average;
  dose-depth by SHIELDOSE-2 kernels; ray-tracing sector shielding with a simple CAD-free box
  model; SEE rate by integrating the device Weibull cross-section over the LET spectrum
  (heavy ions) and the proton cross-section over the proton spectrum, following
  ECSS-E-ST-10-12C; radiation design margin per ECSS-E-HB-10-12A.
- **External tools.** IRBEM (LGPL-3.0-or-later; contains AE8/AP8 as `fly_in_nasa_aeap1` and
  SHIELDOSE-2 v2.10 from NIST) as an optional, dynamically loaded extra. The default install ships
  pre-computed EOSAT-1 orbit-average spectra and SHIELDOSE-2 output tables generated once with
  IRBEM, so students need no Fortran build. AE9/AP9/SPM via IRENE V1.58.001 (AFRL public release,
  2024-03-04; no licence text on the release page): the tool imports IRENE output files that the
  user generates; IRENE is not redistributed. SPENVIS and CREME96 (web services, not open) are
  "further practice" only.
- **Validation benchmarks.** Seltzer, *Updated Calculations for Routine Space-Shielding Radiation
  Dose Estimates: SHIELDOSE-2*, NISTIR 5477 (1994) (V). Ginet et al. 2013, *AE9, AP9 and SPM*,
  Space Sci. Rev. 179, 579–615 (V) for model context and AE8 comparison. ECSS-E-ST-10-04C Rev.1
  (V) and ECSS-E-ST-10-12C / ECSS-E-HB-10-12A (V) for methods and margins; a worked SEE example
  from the handbook to be selected (C). Cross-check: SpaceCDF `physics/radiation.py` screening
  value at the same orbit (consistency only; it is a fit).
- **Effort / priority.** L / P2.

### T11 `orbenv`: density, atomic oxygen, drag lifetime

- **Volumes and chapters.** D3 (neutral atmosphere, AO erosion, drag, solar activity); L2 (25-year
  and ISED 5-year rules); S5 (drag make-up); S2 (surface degradation over life).
- **Purpose.** Neutral environment numbers for EOSAT-1: density along the orbit for a solar
  scenario, AO fluence per surface over the mission, erosion depth of exposed polymers, orbital
  lifetime.
- **Inputs.** Orbit, mission dates, surface list with normals and materials (Kapton, Teflon,
  silicones), drag area and mass, solar scenario (SpaceCDF's NOAA cycle-25 + Hathaway cycle 26).
- **Outputs.** Density and AO number density along orbit and orbit averages; AO fluence per
  surface (ram-facing, tumbling, nadir); erosion depth $d = E_y F$; lifetime with scenario
  spread; figures.
- **Method.** Fluence $F=\int n_O\, v_{rel}\cos\theta\,dt$; erosion yield table by material;
  density from the NRLMSIS 2.1 global-mean table already in SpaceCDF (`disposal.py`, MIT); lifetime
  by importing SpaceCDF `decay_lifetime_years`.
- **External tools.** `pymsis` (MIT wrapper, 0.13.0) as an optional extra for full NRLMSIS 2.1
  runs; the NRLMSIS 2 source carries a non-commercial-use condition and pymsis does not repackage
  it, so the tool never ships it. NRLMSISE-00 (Picone et al. 2002) as the classical comparison.
- **Validation benchmarks.** Emmert et al. 2021, *NRLMSIS 2.0*, Earth and Space Science 8 (V);
  Picone et al. 2002, *NRLMSISE-00*, JGR 107 (V); Banks, de Groh & Backus 2008, *Atomic Oxygen
  Erosion Yield Predictive Tool for Spacecraft Polymers in LEO* (NTRS 20090011780) for yields (V);
  Kapton H reference yield used as calibration case. Lifetime: SpaceCDF calibration case and an
  Orekit/GMAT decay propagation (independent route).
- **Effort / priority.** M / P2.

### T12 `mmod`: meteoroid and debris flux

- **Volumes and chapters.** D3 (MMOD environment), L2 (collision probability and the ISED
  probability limits recorded in SpaceCDF), S1 (shielding and critical-component survivability).
- **Purpose.** Flux versus size, impact count and probability of no penetration per surface for
  EOSAT-1, using open models where licences allow and imported output otherwise.
- **Inputs.** Orbit, mission period, surface areas and orientations, ballistic limit equation
  parameters (single wall); optional ORDEM or MASTER flux table produced by the user.
- **Outputs.** Cumulative flux vs diameter by source, expected impacts $N=\Phi A t$, probability of
  no impact $P=e^{-N}$, ballistic-limit-based penetration probability, figures.
- **Method.** Meteoroids: Grün interplanetary flux with Earth gravitational focusing and shielding
  factors as given in ECSS-E-ST-10-04C Rev.1; debris: importer for ORDEM 3.x and MASTER output
  formats, plus a simple screening fit flagged as such (SpaceCDF already holds one in
  `disposal.py`); single-wall ballistic limit equation.
- **External tools.** ORDEM 3.x (NASA; approved for public release but distributed under a NASA
  software usage agreement) and MASTER/DRAMA (ESA, licence application through the Space Debris
  User Portal): neither can be bundled; the user runs them and the tool imports results. NASA MEM 3
  likewise.
- **Validation benchmarks.** ORDEM 3.1 Model Verification and Validation, Kennedy et al. 2022 (NTRS
  20220002309) and ORDEM 3.1 Software User Guide, Vavrin et al. 2019 (NTRS 20190033393) for import
  format and sample cases (V). Moorhead 2020, *NASA Meteoroid Engineering Model Version 3*
  (NTRS 20200000563) (V). Grün model as stated in ECSS-E-ST-10-04C Rev.1 (V for the standard; table
  values to extract).
- **Effort / priority.** M / P2.

### T13 `dependability`: FMECA, RBD, parts count, derating

- **Volumes and chapters.** D4 (dependability analyses, FMECA, RBD and FTA, reliability prediction,
  derating, critical items); every S-volume (subsystem FMECA rows); V1 (NCR and failure reporting
  links).
- **Purpose.** Worksheet-driven dependability analyses in YAML, with EOSAT-1 failure modes seeded
  from the sim's FDIR and scenario configs (read as data).
- **Sub-commands.** `fmeca` (ECSS-Q-ST-30-02C worksheet: item, function, failure mode, cause,
  local/next/end effect, severity category, detection, compensating provision, probability level,
  criticality number; critical-items list); `rbd` (series/parallel/k-of-n/standby blocks, mission
  reliability $R(t)$, MTTF, importance measures; FTA top-event probability for the same
  structure); `partscount` (λ from a user-supplied failure-rate table with source per row);
  `derate` (applied stress vs ECSS-Q-ST-30-11C Rev.2 derating limits per part family; table in
  data with clause references).
- **Method.** $R_{series}=\prod R_i$, $R_{par}=1-\prod(1-R_i)$,
  $R_{k/n}=\sum_{j=k}^{n}\binom{n}{j}R^j(1-R)^{n-j}$, exponential and Weibull life models; criticality
  per ECSS-Q-ST-30-02C; Monte Carlo on uncertain λ with `--seed`.
- **External tools.** None in-process. The `reliability` Python package is LGPL-3.0 and is not used;
  SpaceCDF's FMECA closure (MIT) shares the worksheet schema.
- **Validation benchmarks.** Closed-form RBD cases (k-of-n, standby) checked by Monte Carlo
  (independent route). ECSS-Q-ST-30-02C, ECSS-Q-ST-30-11C Rev.2 and ECSS-Q-HB-30-08A *Components
  reliability data sources* (2011) (V). Langer & Bouwmeester, *Reliability of CubeSats: Statistical
  Data, Developers' Beliefs and the Way Forward*, SmallSat 2016 (V) as the CubeSat reference class.
  MIL-HDBK-217F Notice 2 as a public failure-rate source (C).
- **Effort / priority.** M / P2.

### T14 `sclink`: spacecraft-side link budget and antennas

- **Volumes and chapters.** S8 (link budget, modulation and coding, antennas, transponder design,
  frequency coordination); P2 (receiver sensitivity, detection probability); O2 (shared with
  satlink-rx).
- **Purpose.** Spacecraft-centred link design: EIRP and G/T trades, data-rate ladder, pass data
  volume, antenna patterns and placement effects; ground-side detail stays in satlink-rx and the
  sim's rfsim.
- **Inputs.** `ttc.yaml` (2025/2200 MHz, tiers 1/16/128 kbps, PA 1/2/5 W, gains, losses),
  `geometry.yaml` antenna positions/boresights, station list and G/T from the planning config,
  coding scheme and required Eb/N0, orbit.
- **Outputs.** Up/down budgets vs elevation, margin per tier, data volume per pass and per day using
  contacts from `c2o_core.orbit`, antenna gain pattern and attitude-dependent gain, figures.
- **Method.** $\frac{C}{N_0}=\mathrm{EIRP}-L_{fs}-L_{atm}-L_{pol}-L_{point}+\frac{G}{T}-k$,
  $L_{fs}=20\log_{10}(4\pi d/\lambda)$, $E_b/N_0 = C/N_0 - 10\log_{10}R_b$, margin against required
  Eb/N0 for the code; atmospheric/rain losses by importing SpaceCDF's ITU-R P.676/P.618 functions;
  patch (cavity model) and dipole closed-form patterns; pointing loss $12(\theta/\theta_{3dB})^2$ dB.
- **External tools.** PyNEC / necpp (GPL-3.0) run as an external program for wire antennas;
  openEMS (GPL-3.0) as an external FDTD route for the patch (P3). GNU Radio (GPL-3.0) stays in the
  sim's rfsim and satlink-rx; `sclink` exchanges budget tables with them as files.
- **Validation benchmarks.** Half-wave dipole 2.15 dBi and patch closed forms checked against NEC2
  (independent route). CCSDS 401.0-B RF and modulation and CCSDS 131.0-B TM synchronisation and
  channel coding performance tables (C). ITU-R P.618 and P.676 as already implemented in SpaceCDF
  (C for current revisions). Consistency: reproduce the margins in
  `sim/docs/LINK_BUDGET_AND_RATES.md` by running `sim/tools/link_budget_ladder.py` externally.
- **Effort / priority.** M / P2.

### T15 `optpay`: optical payload budgets

- **Volumes and chapters.** P1 (imaging geometry, radiometry and SNR, MTF budget, data rate and
  compression, calibration); S4 (pointing and smear); S6 (data handling).
- **Purpose.** Imager budgets for EOSAT-1's pushbroom (8192 px, 5.5 µm, f = 84.5 mm, 12 bit,
  244 Hz line rate).
- **Outputs.** GSD and swath vs altitude (and the config's 240 km ruling vs 273 km geometry
  finding), along-track sampling vs line rate, SNR vs radiance and band, system MTF at Nyquist
  (optics diffraction × detector × smear × jitter from T8 × MTF of motion), raw and compressed data
  rate and volume against storage and downlink (T14).
- **Method.** $\mathrm{GSD}=H p/f$; swath $=2H\tan(\mathrm{FOV}/2)$; signal electrons
  $S=\frac{\pi L \tau_o A_d t_{int}\eta\lambda\Delta\lambda}{4 F^2 h c}$ (bandwidth-integrated in
  code); $\mathrm{SNR}=S/\sqrt{S+N_{dark}+N_{read}^2+N_{q}^2}$; diffraction MTF of a circular
  aperture, detector sinc, linear smear and Gaussian jitter MTFs.
- **External tools.** `prysm` (MIT) and `rayoptics` (BSD-3) as optional extras for numerical MTF and
  first-order optics; both run in-process (licences allow it).
- **Validation benchmarks.** Closed-form diffraction MTF against `prysm` numerical (independent
  route). Morfitt et al. 2015, *Landsat-8 OLI Radiometric Performance On-Orbit*, Remote Sensing 7,
  2208–2237 (V) as the published SNR reference (inputs to be checked as fully published before it
  becomes a test). EOSAT-1 GSD/swath against `payload.yaml` and SpaceCDF `payload_sizing.native_gsd_m`
  (consistency).
- **Effort / priority.** M / P2.

### T16 `ait_kit`: AIT procedures and test reports with the sim MCS as EGSE

- **Volumes and chapters.** V1 (AIT planning, integration sequence, functional and performance
  tests, EGSE, test procedures, test reports, NCRs, environmental test campaign); D2 (verification
  close-out); O1 (commissioning reuse); every S-volume's subsystem test.
- **Purpose.** Make the simulator plus MCS act as the EGSE for a teaching AIT campaign: generate
  procedures, run them, capture as-run logs, produce test reports that close T1 verification items.
- **Sub-commands.** `plan` (integration sequence and test flow from T1 test matrix and T5
  levels); `procedure` (ECSS-E-ST-10-03C-style test procedure: purpose, configuration, pre-conditions,
  steps with expected TM, pass criteria, emitted in the MCS canonical tagged-step YAML of
  `sim/docs/PROCEDURE_SCHEMA.md`, plus a human-readable Markdown version); `run` (upload and start
  through the MCS HTTP API on `:9090`, poll procedure status and telemetry, record as-run log;
  optional `smo-link` for split deployments); `report` (test report with as-run steps, measured
  vs expected, deviations, NCR stubs, evidence link back to T1); `ncr` (non-conformance record
  template and log).
- **Licence note.** All interaction with `sim/` is over HTTP and by writing YAML data files that
  the GPL MCS reads; no sim code is imported.
- **External tools.** The sim MCS and simulator (GPL-3.0) as external services; StrictDoc for report
  rendering optional.
- **Validation.** No numerical benchmark. Tests: generated procedures validate against the canonical
  schema (by running the sim's own validator as an external program); a headless end-to-end run of
  the EPS functional test against the simulator passes; report fields match ECSS-E-ST-10-02C Rev.1
  test report DRD content and ECSS-E-HB-10-03A guidance (V for documents).
- **Effort / priority.** L overall; P1 for `procedure` + `report` templates (V1 drafting needs them),
  P2 for `run` automation.

### T17 `fpga_flow`: open FPGA flow and SEU budget

- **Volumes and chapters.** S6 (OBC architectures, FPGA design flow, verification by simulation,
  SEU mitigation, scrubbing, radiation-tolerant parts).
- **Purpose.** Run a reproducible open flow on small teaching designs and compute SEU budgets.
- **Method.** Flow wrapper (synthesis, place and route, timing report, simulation) driven by YAML;
  SEU budget: configuration upset rate $\lambda = \sigma_{bit} N_{bits}\Phi$ (from T10 rates),
  scrubbing period vs mean time to functional failure, TMR voter reliability
  $R_{TMR}=3R^2-2R^3$, EDAC on memories.
- **External tools.** Yosys (ISC) and nextpnr (ISC) for synthesis and place-and-route (could be
  called in-process, but run as programs for simplicity); GHDL (GPL-2.0) and Verilator
  (LGPL-3.0-only or Artistic-2.0) as external simulators; cocotb (BSD-3) and Amaranth (BSD-2) as
  optional in-process test and HDL libraries; edalize/FuseSoC (BSD) as an alternative flow driver.
- **Validation.** Toolchain smoke tests on an iCE40 or ECP5 reference design; TMR closed form vs Monte
  Carlo; SEU rate example from ECSS-E-HB-10-12A (C).
- **Effort / priority.** M / P3.

### T18 `fsw_kit`: flight-software analysis helpers

- **Volumes and chapters.** S7 (architecture, PUS-C services, scheduling, FDIR implementation,
  verification).
- **Purpose.** Analysis helpers only; generation of F′ projects belongs to SpaceCDF (R1 X4).
- **Method.** Rate-monotonic schedulability test $U=\sum C_i/T_i \le n(2^{1/n}-1)$ and response-time
  analysis; TM/TC dictionary diff between `sim/configs/eosat1/commands/tc_catalog.yaml` and
  `telemetry/*.yaml` (read as data) and an F′ JSON dictionary; PUS-C service and subservice
  coverage matrix from `mcs/pus_services.yaml`.
- **External tools.** `fprime-tools` (Apache-2.0, 4.4.0) as optional; cFS (Apache-2.0) referenced.
- **Validation.** Liu–Layland bound and exact response-time cases (textbook closed forms, open
  lecture notes to be cited by S7, C); dictionary diff tested on the EOSAT-1 catalogue.
- **Effort / priority.** M / P3.

### T19 `launch_if`: launch interface compliance and procurement sheets

- **Volumes and chapters.** V2 (dispenser interface, ICD with the launch broker, mass properties
  and CoM limits, inhibits and RBF, deliverables, procurement of EEE parts and units); S1; L1.
- **Purpose.** Check EOSAT-1 against a dispenser specification supplied as YAML (envelope, rail
  contact, mass, CoM offset, deployables, inhibit count, test levels handed to T5) and produce the
  compliance matrix and a procurement sheet (BOM with lead time, part grade, export classification
  field left for L1).
- **Method.** Table checks; CoM from the loader's mass properties; margins via `c2o_core.margins`.
- **Validation.** Schema tests; CubeSat Design Specification and NASA LSP-REQ-317.01 values (C)
  entered as data files with clause references; the code holds no limits.
- **Effort / priority.** S / P2.

### T20 `compliance`: debris-mitigation compliance report

- **Volumes and chapters.** L2 (disposal, casualty risk, collision probability, licensing evidence);
  L1 (ISED filing evidence).
- **Purpose.** A thin report generator over SpaceCDF's `assess_disposal`, `reentry_casualty` and
  ISED rules, T11 lifetime and T12 flux, producing the evidence table a licence filing needs and
  placing an imported DAS or DRAMA result beside it (as SpaceCDF already allows).
- **Validation.** Consistency with SpaceCDF outputs. The tool's rule file names the decision as
  SMSE-009-26 (note corrected 2026-12-15); SpaceCDF's own comment still calls the number
  unconfirmed. Each rule row carries its source and a confidence, and rows taken from the research
  reading alone are marked to be confirmed against the decision text before L1 or L2 cite them.
- **Effort / priority.** S / P3.

---

## 4. Dependencies and build order

```mermaid
graph TD
  core[T0 c2o_core] --> se[T1 se_trace]
  core --> st[T3 struct]
  core --> tl[T5 testlevels]
  core --> th[T6 thermnet]
  core --> pw[T7 powerbal]
  core --> ad[T8 adcsbud]
  core --> oe[T11 orbenv]
  se --> rp[T2 review_pack]
  se --> ait[T16 ait_kit]
  tl --> ait
  th --> tl
  st --> tl
  st --> fe[T4 fe_bridge]
  oe --> ad
  oe --> dv[T9 dvbud]
  core --> rad[T10 radenv]
  rad --> pw
  rad --> fpga[T17 fpga_flow]
  core --> mm[T12 mmod]
  oe --> cmp[T20 compliance]
  mm --> cmp
  core --> dep[T13 dependability]
  dep --> se
  core --> lk[T14 sclink]
  ad --> op[T15 optpay]
  lk --> op
  st --> li[T19 launch_if]
  tl --> li
  core --> fsw[T18 fsw_kit]
  scdf[(SpaceCDF physics, MIT)] -.import.-> oe
  scdf -.import.-> dv
  scdf -.import.-> lk
  scdf -.import.-> cmp
  sim[(sim/, GPL: external process / HTTP only)] -.cross-check.-> th
  sim -.cross-check.-> pw
  sim -.cross-check.-> lk
  sim -.EGSE.-> ait
```

Soft dependencies (T6 → T5 for TVAC margins, T10 → T7 for cell degradation, T11 → T8 for drag
density) have fallbacks: the downstream tool accepts the value as a plain input until the upstream
tool exists.

**Build order.**

| Wave | Tools | Unblocks |
|---|---|---|
| 0 | T0 `c2o_core` (loader, units, orbit, margins, bench, plotting, i18n) | everything |
| 1 (priority volumes) | **T1 `se_trace`** (D2, V1), **T3 `struct`** (S1), **T5 `testlevels`** (V1, S1, S2), **T6 `thermnet`** steady/transient + heat loads + heaters (S2), **T7 `powerbal`** (S3), **T8 `adcsbud`** (S4) | worked examples of D2, S1, S2, S3, S4, V1 |
| 1b | T16 `ait_kit` procedure and report templates | V1 test chapters |
| 2 | T11 `orbenv`, T10 `radenv`, T12 `mmod`, T13 `dependability`, T9 `dvbud`, T14 `sclink`, T15 `optpay`, T19 `launch_if`, T2 `review_pack`, T4 `fe_bridge`, T16 `run` automation, T6 view factors and correlation | D3, D4, S5, S8, P1, P2, V2 and the S1 FE chapter |
| 3 | T17 `fpga_flow`, T18 `fsw_kit`, T20 `compliance` | S6, S7, L1, L2 |

The six first tools the priority volumes need, after the core: **`se_trace`, `struct`,
`testlevels`, `thermnet`, `powerbal`, `adcsbud`**.

---

## 5. Risks and open questions for the author

1. **GPL boundary with `sim/`.** The cleanest consistency between `thermnet`/`powerbal` and the
   flying simulator would be shared code, but MIT tools cannot import GPL modules. You hold the
   copyright in `sim/`: would you dual-license (or relicense to MIT) the pure, engine-free
   modules (`smo_common/orbit/eclipse.py`, `models/thermal_network.py`, the EPS loss stack), or
   keep the clean-room reimplementation plus external-process cross-checks proposed here?
2. **Depending on SpaceCDF.** Importing `spacecdf-common` (MIT) keeps one disposal, ITU-R and
   casualty model, but pulls SpaceCDF's dependency set into every tool that uses it. Should the
   reused physics move to a small shared MIT package (for example `shared/c2o-physics`) that both
   SpaceCDF and `tools/` depend on?
3. **Where EOSAT-1 extensions live.** The brief puts extensions in each volume's
   `EOSAT1_EXTENSIONS.md`. Tools need them as data. Proposal: each volume also keeps an
   `eosat1_extensions.yaml` that the core loader merges, and the editor's reconciled set is
   promoted to one `tools/c2o_core/data/eosat1_extensions.yaml`. Agreed?
4. **Radiation model access.** AE8/AP8 and SHIELDOSE-2 via IRBEM (LGPL, Fortran build) with
   pre-computed EOSAT-1 tables shipped, and AE9/AP9 only as user-run IRENE output (no licence text
   on the AFRL release page). Is that acceptable for D3, or do you want AE9/AP9 numbers in the
   book itself (which then rely on a tool students must download separately)?
5. **Restricted data.** NRLMSIS 2.x carries a non-commercial clause; ORDEM and MASTER need usage
   agreements. The tools ship only derived global-mean tables and import user outputs. Confirm that
   shipping the derived NRLMSIS 2.1 density table (already in SpaceCDF) is within its terms.
6. **Default FE solver.** CalculiX (FreeCAD's solver, English docs) or Code_Aster (French
   documentation, heavier install) as the primary route in S1 and `fe_bridge`?
7. **Unconfirmed references.** Items marked C in §6 (NASA-HDBK-7005, NASA-STD-7003, ESA pointing
   handbook, LSP-REQ-317.01, CubeSat Design Specification, CCSDS 401.0-B and 131.0-B, MIL-HDBK-217F,
   current ITU-R revisions, the GEVS revision letter, the CanX-7 source) must be checked before any
   volume or test cites them.
8. **satlink-rx and Orrery** sit in the owner's working copy at the repository root and are ignored
   by git, so a clone does not hold them (corrected 2026-12-15). The `sclink` ↔ satlink-rx and
   `mmod`/`compliance` ↔ Orrery interfaces are still unverified: T14 and T20 were built without
   reading either folder.

---

## 6. References used in this map

Checked 2026-12-01 unless marked R1 (checked in `docs/plan_2026-11/R1_design_tools.md`,
2026-10-30). Status V = confirmed (title, identifier and access); C = to confirm.

### Standards and handbooks (open)

| Reference | URL | Status | Supports |
|---|---|---|---|
| ECSS active standards list (E-ST-10-02C Rev.1, E-ST-10-03C Rev.1, E-ST-10-04C Rev.1, E-ST-10-06C, E-ST-10-12C, E-ST-20-08C Rev.2, E-ST-31C, E-ST-32-10C Rev.2, E-ST-60-10C, Q-ST-30-02C, Q-ST-30-11C Rev.2) | https://ecss.nl/standards/active-standards/ | V | T1, T3, T5, T6, T7, T8, T10, T12, T13 |
| ECSS active handbooks list (E-HB-10-02A, E-HB-10-03A 2022, E-HB-10-12A 2010, E-HB-20-02A 2015, E-HB-31-01 Part 1A 2011, E-HB-32-23A Rev.1 2023, E-HB-32-25A 2015, E-HB-32-26A 2013, E-HB-60-10A 2010, Q-HB-30-08A 2011) | https://ecss.nl/hbs/active-handbooks/ | V | T3, T5, T6, T7, T8, T10, T13 |
| GSFC-STD-7000, *General Environmental Verification Standard (GEVS)*, document date 2021-04-28 (revision letter B to confirm) | https://standards.nasa.gov/standard/GSFC/GSFC-STD-7000 | V (letter C) | T5 |
| NASA-STD-5001, *Structural Design and Test Factors of Safety for Spaceflight Hardware* (2014, change 2022-10-24) | https://standards.nasa.gov/standard/NASA/NASA-STD-5001 | V | T3 |
| NASA-STD-5020, *Requirements for Threaded Fastening Systems in Spaceflight Hardware* (2021-08-06) | https://standards.nasa.gov/standard/NASA/NASA-STD-5020 | V | T3 |
| NASA-STD-7001, *Payload Vibroacoustic Test Criteria* (2026-07-14) | https://standards.nasa.gov/standard/NASA/NASA-STD-7001 | V | T5 |
| NASA-HDBK-7005, *Dynamic Environmental Criteria* | https://standards.nasa.gov/standard/NASA/NASA-HDBK-7005 | C (page refused access) | T3, T5 |
| NASA-STD-7003, pyroshock test criteria | https://standards.nasa.gov/standard/NASA/NASA-STD-7003 | C (page refused access) | T5 |
| ESA *Pointing Error Engineering Handbook*, ESSB-HB-E-003 | — | C | T8 |
| NASA LSP-REQ-317.01; CubeSat Design Specification | — | C | T5, T19 |
| CCSDS 401.0-B; CCSDS 131.0-B | — | C | T14 |
| MIL-HDBK-217F Notice 2 | — | C | T13 |
| ITU-R P.618, P.676 (as implemented in SpaceCDF) | — | C (current revisions) | T14 |

### Reports and papers (open)

| Reference | URL | Status | Supports |
|---|---|---|---|
| Leissa, A. W., *Vibration of Plates*, NASA SP-160, 1969 | https://ntrs.nasa.gov/citations/19700009156 | V | T3, T4 |
| Barrett, R. T., *Fastener Design Manual*, NASA RP-1228, 1990 | https://ntrs.nasa.gov/citations/19900009424 | V | T3 |
| Anderson, B. J., Justus, C. G., Batts, G. W., *Guidelines for the Selection of Near-Earth Thermal Environment Parameters for Spacecraft Design*, NASA/TM-2001-211221, 2001 | https://ntrs.nasa.gov/citations/20020004360 | V | T6 |
| *Spacecraft Magnetic Torques*, NASA SP-8018, 1969 | https://ntrs.nasa.gov/citations/19690020961 | V | T8 |
| *Spacecraft Gravitational Torques*, NASA SP-8024, 1969 | https://ntrs.nasa.gov/citations/19700014113 | V | T8 |
| Tada, H. Y., Carter, J. R., Anspaugh, B. E., Downing, R. G., *Solar Cell Radiation Handbook*, JPL Publication 82-69 (NASA-CR-169662), 1982 | https://ntrs.nasa.gov/citations/19830006416 | V | T7 |
| Seltzer, S. M., *Updated Calculations for Routine Space-Shielding Radiation Dose Estimates: SHIELDOSE-2*, NISTIR 5477, NIST, 1994 | https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir5477.pdf | V | T10 |
| Ginet, G. P., O'Brien, T. P., Huston, S. L., Johnston, W. R., et al., *AE9, AP9 and SPM: New Models for Specifying the Trapped Energetic Particle and Space Plasma Environment*, Space Sci. Rev. 179, 579–615, 2013, doi:10.1007/s11214-013-9964-y | https://doi.org/10.1007/s11214-013-9964-y | V | T10 |
| Emmert, J. T., Drob, D. P., Picone, J. M., Siskind, D. E., et al., *NRLMSIS 2.0: A Whole-Atmosphere Empirical Model of Temperature and Neutral Species Densities*, Earth and Space Science 8, 2021, doi:10.1029/2020EA001321 | https://doi.org/10.1029/2020EA001321 | V | T11 |
| Picone, J. M., Hedin, A. E., Drob, D. P., Aikin, A. C., *NRLMSISE-00 empirical model of the atmosphere*, JGR Space Physics 107, 2002, doi:10.1029/2002JA009430 | https://doi.org/10.1029/2002JA009430 | V | T11 |
| Banks, B. A., de Groh, K. K., Backus, J. A., *Atomic Oxygen Erosion Yield Predictive Tool for Spacecraft Polymers in Low Earth Orbit*, 2008 | https://ntrs.nasa.gov/citations/20090011780 | V | T11 |
| Kennedy, T., Matney, M., Cowardin, H., Manis, A., et al., *NASA ORDEM 3.1: Model Verification and Validation*, 2022 | https://ntrs.nasa.gov/citations/20220002309 | V | T12 |
| Vavrin, A. B., Manis, A. P., Seago, J., Gates, D., et al., *NASA ORDEM 3.1 Software User Guide*, 2019 | https://ntrs.nasa.gov/citations/20190033393 | V | T12 |
| Moorhead, A. V., *NASA Meteoroid Engineering Model (MEM) Version 3*, 2020 | https://ntrs.nasa.gov/citations/20200000563 | V | T12 |
| Morfitt, R., Barsi, J., Levy, R., Markham, B., et al., *Landsat-8 Operational Land Imager (OLI) Radiometric Performance On-Orbit*, Remote Sensing 7, 2208–2237, 2015, doi:10.3390/rs70202208 | https://doi.org/10.3390/rs70202208 | V | T15 |
| Langer, M., Bouwmeester, J., *Reliability of CubeSats: Statistical Data, Developers' Beliefs and the Way Forward*, Small Satellite Conference 2016 | https://digitalcommons.usu.edu/smallsat/2016/TS10AdvTech2/4/ | V (title, URL) | T13 |
| Howell, J. R., *A Catalog of Radiation Heat Transfer Configuration Factors* | http://www.thermalradiation.net/indexCat.html | V | T6 |
| SATMO open CubeSat thermal model, arXiv:2512.07896 | https://arxiv.org/abs/2512.07896v1 | R1 | T6 |
| Meijering 2024, TU Delft MSc, modular thermal analysis tool | https://repository.tudelft.nl/record/uuid:74339e69-0fdb-4ce9-96d1-a909e729fb96 | R1 | T6 |

### Software and data (licences)

| Item | Licence / terms (as checked) | Use in C2O |
|---|---|---|
| CalculiX ccx 2.24 (dhondt.de) | GPL-2.0 | external program (T4) |
| Code_Aster (gitlab.com/codeaster/src `LICENSE`) | GPL-3.0 | external program (T4) |
| Gmsh 4.15.2 (PyPI) | GPL-2.0-or-later | external program (T4) |
| pyNastran 1.4.1 (repo `LICENSE.md`) | BSD-3-Clause-style; file I/O only, no solver | optional in-process extra (T4) |
| FreeCAD 1.1 | LGPL-2.1+ (R1) | interactive front end only |
| IRBEM (PRBEM/IRBEM source headers) | LGPL-3.0-or-later; contains AE8/AP8 and SHIELDOSE-2 v2.10 | optional dynamically loaded extra; offline table generation (T10) |
| IRENE AE9/AP9/SPM V1.58.001, 2024-03-04 (vdl.afrl.af.mil) | public release; no licence text on release page | user-run; output import only (T10) |
| ORDEM 3.x (orbitaldebris.jsc.nasa.gov) | approved for public release; NASA software usage agreement required | user-run; output import only (T12) |
| MASTER / DRAMA (sdup.esoc.esa.int) | ESA licence application via portal | user-run; output import only (T12, T20) |
| pymsis 0.13.0 | MIT wrapper; NRLMSIS 2 source non-commercial, not repackaged | optional extra (T11) |
| nrlmsise00 0.1.2 | GPL-2.0 | not used |
| Basilisk `bsk` 2.12.2 | ISC | optional cross-check (T8) |
| orekit-jpype 13.1.9.0 | Apache-2.0 (needs JVM) | optional cross-check (T9, T11) |
| GMAT R2025a | Apache-2.0 (R1) | optional script cross-check (T9) |
| sgp4 2.27; skyfield 1.55 | MIT | in-process (T0) |
| PyBaMM 26.11 | BSD-3-Clause | optional extra (T7) |
| pyviewfactor 1.1.1 | MIT | optional extra (T6) |
| prysm 0.21.1; rayoptics 0.9.10 | MIT; BSD-3-Clause | optional extras (T15) |
| PyNEC / necpp 2.4.1 | GPL-3.0-only | external program (T14) |
| openEMS | GPL-3.0 | external program (T14, P3) |
| GNU Radio | GPL-3.0 | stays in sim rfsim / satlink-rx |
| Yosys; nextpnr | ISC; ISC | external programs (T17) |
| GHDL | GPL-2.0 | external program (T17) |
| Verilator | LGPL-3.0-only or Artistic-2.0 | external program (T17) |
| cocotb 2.1.0; Amaranth 0.5.10; edalize, FuseSoC | BSD-3; BSD-2; BSD | optional extras (T17) |
| F′ (nasa/fprime), fprime-tools 4.4.0; cFS | Apache-2.0 | optional (T18); generation in SpaceCDF (R1) |
| StrictDoc 0.32.4; reqif | Apache-2.0 | optional (T1, T2) |
| reliability 0.9.0 | LGPL-3.0 | not used (T13 uses scipy) |
| numpy, scipy, matplotlib, pyyaml, jinja2, pydantic | BSD / PSF / MIT | in-process |

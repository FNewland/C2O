# S1 — Tools


> **Review note, 2026-12-03.** The series tool map (`tools/TOOL_MAP.md`) has since fixed the tool names: the methods listed below as `structloads`, `handcalc`, `boltjoint` and `randvib` belong to T3 `struct` (planned), `fe-route` and its correlation functions to T4 `fe_bridge` (planned), and `testlevels` is T5, released in `tools/testlevels/` with EOSAT-1's 8.19 g rms envelope among its benchmarks. The chapters use the tool-map names; the requirements below still apply.

What *Spacecraft Structures* needs from software: capabilities that already exist in this repository, and new C2O tools
to build under `tools/<name>/` (MIT licence, `tools/LICENSE`; each a small Python package with README, CLI, YAML inputs
and tests that reproduce published benchmarks). `tools/TOOL_MAP.md` does not yet exist (checked 2026-12-01: `tools/`
holds only `LICENSE`), so no other volume has claimed these names; the editor should register them there. Benchmarks are
all open documents listed in `SOURCES.md`.

## 1. Existing capabilities in the repository

| Capability | Where | What S1 uses it for | Chapters |
|---|---|---|---|
| EOSAT-1 configuration loader and geometry cross-check | `sim/packages/smo-common/src/smo_common/config/loader.py`, `config/geometry.py` (`validate_geometry`) | Read masses, envelope, unit positions; the analysis scripts read the YAML directly and follow the same keys | 1, 4, 12, App. D |
| Wing deployment model (burn wire + spring, 30 s, per-wing status bits, deployment timer) | `sim/packages/smo-simulator/src/smo_simulator/models/eps_basic.py` (`wing_py_deployed`, `wing_deploy_timer`, `wing_deploy_time_s`) | Links the mechanism design of Ch. 11 to the telemetry an operator sees in LEOP-004 (O1 Ch. 14) | 11 |
| Antenna burn-wire deployment with stowed / deployed / partial-jammed sensor states | `.../models/ttc_basic.py` (`antenna_deployed`, `antenna_deployment_sensor`) | Failure modes of a release mechanism and how they appear in telemetry | 11 |
| Separation and early-orbit scenarios | `sim/configs/eosat1/scenarios/separation.yaml`, `separation_sequence.yaml`, `eps_solar_panel_loss.yaml`, `eps_sada_stuck.yaml` | Problems in Ch. 11: what a partial deployment or a stuck drive does to the mission | 11, 14 |
| Attitude dynamics with the configured inertia and B-dot detumble | `.../models/aocs_basic.py`; `subsystems/aocs.yaml` | Separation tip-off and detumble time as a function of mass properties (Ch. 11, 12); the stowed-vs-deployed inertia finding (E-15) | 11, 12 |
| Propulsion model with thrust-offset torque and mass depletion | `.../models/prop_basic.py`; `subsystems/prop.yaml` (`thrust_offset_mm`) | CG–thrust-line offset check (NUMBERS H1b.4) and CG migration with propellant | 12 |
| Thermal network with node masses and temperatures | `.../models/thermal_network.py`, `tcs_basic.py`; `subsystems/tcs.yaml` | Temperature fields as input to thermo-elastic loads and bolt-preload change with temperature | 3, 7, 12 |
| Power budget tool | `sim/tools/power_budget.py` | Consequence of losing one wing (power-positive or not) for the mechanism criticality argument | 11 |
| SpaceCDF parametric structure mass and launch loads | `design/packages/spacecdf-common/src/spacecdf_common/physics/structures.py` (`estimate_structure_mass`, `launch_loads`); agent `design/packages/spacecdf-agents/src/spacecdf_agents/tier1/structure.py` | Phase A starting point in Ch. 1 (parametric 6U frame 0.70 kg plus 3 % fasteners), contrasted with the bottom-up breakdown (E-08). Note for the editor: `launch_loads("falcon_9")` = (6.0, 2.0) g is a primary-payload figure; a dispensed CubeSat uses RPUG Table 4-1 (10 g, 17 g) | 1, 2 |

None of these is modified by this volume.

## 2. New C2O tools

### 2.1 `tools/structloads/` — loads, factors, margins and mass properties

- **Purpose.** Turn limit loads into design loads under a chosen standard and compute margins of safety; build mass
  properties (mass, CG, inertia) from a unit list.
- **Inputs (YAML).** Unit list (mass, centroid, optional own inertia); load cases (load factors per axis, combination
  rule); standard (`ecss-e-st-32-10`, `gevs`, `nasa-std-5001`) with KQ, KP, KM, KLD, FOS overrides; element stresses or
  forces with allowables.
- **Method.** ECSS-E-ST-32-10 Fig. 4-1/Table 4-1 chain (DLL = KQ·KP·KM·LL; DYL = FOSY·KLD·DLL; DUL = FOSU·KLD·DLL);
  GEVS Table 2.2-3 and NASA-STD-5001B Table 1 alternatives; MoS = allowable/(factor × applied) − 1; parallel-axis
  inertia; CG against CDS / deployer boxes.
- **Validation benchmarks (open).** (1) ECSS-E-ST-32-10 Tables 4-1 to 4-3: reproduce the multipliers 1.65/1.875 (KM 1.2)
  and 1.375/1.5625 (KM 1.0) of NUMBERS H6. (2) GEVS Table 2.2-2/2.2-3 values. (3) Uniform-box inertia closed form vs
  `aocs.yaml` (NUMBERS H2.1). (4) D1 Ch. 12 §12.1.6 rail worked example (MoS ≈ 262 yield).
- **Chapters.** 2, 4, 5, 7, 12; App. B.

### 2.2 `tools/handcalc/` — beam, column, plate and shell hand analysis

- **Purpose.** Closed-form stress, deflection, buckling and natural frequency for the members of a CubeSat structure.
- **Inputs.** Section (rectangular, tube, angle, rail; or sandwich faces and core), material, length or panel size,
  boundary conditions, loads.
- **Method.** Euler–Bernoulli beams (bending, shear flow, torsion of thin-walled sections); Euler and Johnson columns;
  plate bending and frequencies from Leissa's solutions (SSSS, CCCC, CFFF, point-supported where tabulated); sandwich
  panel stiffness and face wrinkling / shear crimping checks; cylinder buckling with SP-8007 knock-down.
- **Validation benchmarks.** (1) NASA SP-160 tabulated frequency parameters for rectangular plates (SSSS, CCCC, cantilever).
  (2) NASA SP-8007 knock-down curve values. (3) CalculiX User's Manual §5.1 cantilever beam (deflection and frequency).
  (4) The FD eigen-solve of NUMBERS H4 (closed form vs numerical to 0.001 %).
- **Chapters.** 5, 6, 11, 12.

### 2.3 `tools/boltjoint/` — preloaded bolted joint analysis

- **Purpose.** Preload range, joint stiffness, separation, slip, bolt and thread strength, with temperature effects.
- **Inputs.** Fastener (size, material, thread), torque and its scatter or nut factor range, clamped stack (materials,
  thicknesses), external axial and shear loads per bolt, temperatures.
- **Method.** NASA-TM-106943 and ECSS-E-HB-32-23 approach: preload limits from torque scatter and nut-factor range;
  stiffness ratio and load-introduction factor; separation and slip margins; NASA-STD-5020B requirements for
  separation and ultimate checks; thermal preload change from CTE mismatch.
- **Validation benchmarks.** (1) Worked example(s) in NASA-TM-106943. (2) Worked examples in NASA RP-1228. (3) Example
  cases in ECSS-E-HB-32-23A Rev.1. The tool's tests reproduce their published numbers to the stated precision.
- **Chapters.** 7, 12.

### 2.4 `tools/randvib/` — modal, Miles and random-vibration response calculator

- **Purpose.** PSD arithmetic and response of simple systems to random and sine base excitation; lumped-mass modal
  analysis with effective mass.
- **Inputs.** PSD breakpoints (g²/Hz vs Hz) or tables; SDOF/MDOF lumped models (masses, springs, damping); Q.
- **Method.** Exact log-log integration of PSD segments (g_rms); Miles' equation and exact SDOF integration of
  |H(f)|²·PSD; response PSD, 1σ/3σ, number of positive zero crossings (Rice) and Miner damage; generalised eigenproblem
  K φ = ω² M φ (`scipy.linalg.eigh`), modal participation and effective mass; SRS of a time history by direct SDOF
  integration.
- **Validation benchmarks.** (1) GEVS Table 2.4-4: 6.8 g rms; Table 2.4-3: 14.1 / 10.0 g rms. (2) SpaceX RPUG Table 4-6:
  5.57 g rms. (3) Miles vs exact SDOF (NUMBERS H5: agreement to 0.08 % on a flat region). (4) Effective masses summing
  to total mass (ECSS-E-ST-32-11 definition) on a 2-DOF closed-form case.
- **Chapters.** 2, 8, 9, 13.

### 2.5 `tools/testlevels/` — test-level derivation (shared with V1)

- **Purpose.** Derive qualification, acceptance and protoflight levels from launcher MPEs and standards; produce the test
  specification tables and plots.
- **Inputs.** Launcher/deployer MPE (random, sine, acoustic, shock), test approach (qualification / acceptance /
  protoflight), standard (ECSS-E-ST-10-03 tables, GEVS Table 2.2-2, launcher table), workmanship floor, mass-dependent
  reductions, design-load limits for notching.
- **Method.** Margin application (+3 dB / +6 dB on PSD; × KQ on sine; +3 dB on SRS), enveloping against workmanship on a
  log grid, durations and sweep rates; primary notching of sine and random inputs against design limit loads using an
  SDOF or modal model from `randvib`; output of g_rms and test tolerance bands (ECSS-E-ST-10-03 tolerances).
- **Validation benchmarks.** (1) GEVS Table 2.4-3 acceptance vs qualification (exactly +3 dB, 10.0 → 14.1 g rms).
  (2) NUMBERS H3.5 EOSAT-1 envelope 8.19 g rms (bounds check). (3) RPUG Table 6-1/6-2 level rules reproduced for the
  three test approaches.
- **Ownership.** Shared with V1 (*Assembly, Integration and Test*). S1 supplies the structural-margin and notching
  functions; V1 owns the facility-side functions (tolerances, control strategy, sequencing). The editor decides which
  volume holds the package; it depends on `randvib`.
- **Chapters.** 2, 13; V1.

### 2.6 `tools/fe-route/` — scripted route through an open FE solver

- **Purpose.** Build, check and run a finite element model of EOSAT-1 (or any CubeSat frame) with free software, from a
  YAML description to modes, static stresses and random response.
- **Inputs.** Parametric 6U frame and deck geometry (YAML), lumped unit masses from the E-10 layout, material cards,
  boundary condition set (rails fixed, or dispenser-representative springs), load cases, PSD input.
- **Method.** Gmsh Python API for geometry and shell/beam/solid meshing; writer for CalculiX `.inp` decks (shell S8R/S4,
  beam B32, point mass, *RIGID BODY / *COUPLING for unit attachment); runs `ccx` for *FREQUENCY, *STATIC (unit-g), and
  *MODAL DYNAMIC or *STEADY STATE DYNAMICS for base-excitation response; reads `.dat`/`.frd`. Implements the
  ECSS-E-ST-32-03 checks as automatic pass/fail: free-free run with six rigid-body modes near 0 Hz; rigid-body strain
  energy and residual forces under unit translations/rotations; unit-g load resultant equal to reactions; model mass and
  CG equal to the unit list; isothermal stress-free check. Optional code_aster deck writer for the cross-solver check.
- **Validation benchmarks.** (1) CalculiX User's Manual §5.1 cantilever beam. (2) NASA SP-160 rectangular plate
  frequencies (SSSS and CFFF) on shell meshes, with mesh-convergence study. (3) Euler–Bernoulli cantilever frequencies
  (closed form). (4) ECSS-E-ST-32-03 typical thresholds (rigid-body strain energy ≤ 1E-3 J; residual force ≤ 0.1 N for
  unit motion). (5) Model mass and CG vs NUMBERS H1b.
- **Chapters.** 10, 12, 14; App. B.

### 2.7 Correlation functions (inside `fe-route`)

- **Purpose.** Compare test and analysis modes.
- **Method.** MAC, cross-orthogonality with the analysis mass matrix, frequency deviation, effective-mass comparison;
  pass/fail against ECSS-E-ST-32-11 Table 5-3 example criteria; simple model updating (stiffness scaling of joint
  springs by least squares on frequencies).
- **Validation benchmarks.** MAC = 1 for identical and 0 for orthogonal vectors; synthetic "test" generated from a
  perturbed beam model and recovered by the update; ECSS-E-ST-32-11 Table 5-3 thresholds.
- **Chapters.** 14.

## 3. Software the volume assumes on the reader's machine

Python 3.11+ with numpy, scipy, matplotlib, PyYAML; Gmsh 4.15 (Python API); CalculiX ccx 2.24 (binary packages exist
for Linux, Windows and macOS through the project site and distributions). code_aster and SALOME are optional. The
analysis scripts in `analysis/` use only the Python stack; FE runs are cached as result files so that the book builds
without CalculiX installed.

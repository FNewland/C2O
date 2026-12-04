# L2 *Space Sustainability* — tools

What the volume needs from software: existing capabilities in `sim/` and Orrery, and new C2O
tools under `tools/<name>/` (MIT licence, README, CLI, YAML inputs, tests reproducing open
benchmarks; DRAFTING_BRIEF §8). `tools/TOOL_MAP.md` does not exist yet (only
`tools/LICENSE` is present), so no ownership could be checked; every new tool below is a
**proposal** for the editor to allocate. Nothing has been built.

## 1. Existing capabilities used as they are

### 1.1 EOSAT-1 simulator and mission control (`sim/`)

| Capability | Module or file | Used for | Chapters |
|---|---|---|---|
| SGP4 propagation from the frozen TLE; Δv applied as an impulse with TLE re-fit (`apply_delta_v`) | `sim/packages/smo-common/src/smo_common/orbit/propagator.py` (`OrbitPropagator`) | Showing the disposal burns of NOM-014 changing the orbit; perigee after each burn | 6, 15 |
| Blowdown propulsion model: thrust, Isp(P), `dv_remaining`, arm interlocks, burn aborts | `sim/packages/smo-simulator/src/smo_simulator/models/prop_basic.py` (`PropBasicModel`) | Disposal-reserve monitoring; residual propellant and pressurant at passivation | 6, 7 |
| Orbit geometry, eclipses, passes | `sim/tools/orbit_tools.py`, `sim/packages/smo-common/src/smo_common/orbit/eclipse.py` | Daylight burn windows; brightness geometry (Sun–satellite–observer) | 6, 11 |
| Power budget by profile | `sim/tools/power_budget.py` | Battery discharge time after EOL-001 opens the charge path | 7 |
| Contact statistics | `sim/tools/pass_gap_analysis.py` | Response time to a conjunction warning (ESSBSTU007 two-day manoeuvre requirement) | 9 |
| Scenarios | `sim/configs/eosat1/scenarios/prop_burn_eclipse_power.yaml` (conjunction-driven CAM), `debris_impact_hermes3.yaml` (small-debris strike), `prop_slow_leak.yaml`, `prop_underperformance.yaml` | Problems: CAM under constraints; impact consequences; disposal-capability loss | 6, 9 |
| End-of-life procedures | `sim/configs/eosat1/procedures/nominal/eol_disposal.md` (NOM-014) and the EOL-001 to EOL-003 cards of O1 | The link from design-for-disposal to operations | 6, 7, 15 |

### 1.2 Orrery (`C2O/orrery/`, own repository; used by O3)

Orrery is not on this machine (it is ignored by the C2O Git and was not checked out), so the
names below are taken from O3's chapters and must be confirmed against the code (PLAN open
question 8).

| Capability | Orrery module (as cited in O3) | Used for | Chapters |
|---|---|---|---|
| Drag decay integrator; lifetime vs altitude | `drag.integrate_decay`, `drag.circular_lifetime_years` | Cross-check of L2's lifetime tool; lifetime maps | 3 |
| Probabilistic lifetime forecast and compliance class | `orrery.analytics.lifetime.forecast`, `lifetime.disposal_checks` | "Compliant / marginal / non-compliant" against 5 and 25 years with p50/p90 | 3, 5 |
| Shell population model from the public catalogue | `orbits_data.build_shell_model`, `orbits_model.simulate` | Spatial density at 513 km; capacity scenarios | 2, 10 |
| 2-D collision probability | `conjunction.pc_circle_2d` | Pc of a sample conjunction for EOSAT-1 | 9 |
| Casualty expectation with latitude weighting | `orrery.risk.ground.casualty` | EOSAT-1 casualty expectation from surviving fragments | 8 |
| Environment-tier indicators (disposal compliance 5 y/25 y) | `env.disposal_compliance_25y`, `_5y` | Fleet-level compliance statistics | 4, 10 |

## 2. New C2O tools (proposed)

Priority: **P1** needed for the core worked examples; **P2** needed for one chapter;
**P3** useful, can be replaced by an analysis script.

### T1 `tools/lifetime/` — orbital lifetime and disposal compliance check (P1; shared with S5 and D3)

- **Purpose.** One open tool for the question every volume asks: how long does this object
  stay up, and does it meet a 5- or 25-year rule with a stated probability? S5 (*Orbit
  Determination, Control and Propulsion*) needs it for disposal Δv sizing and D3 (*Space
  Environment*) for atmosphere-model teaching; L2 needs the compliance verdict.
- **Inputs (YAML).** Orbit (a, e or h_a, h_p, i), mass, C_D, area or B, epoch, end of mission,
  atmosphere model (`cira72_exp` with activity scaling as prop.yaml; `nrlmsis` via the open
  `pymsis` package; `ecss` reference profiles), solar-activity scenario or ensemble, rule set
  (5 y, 25 y; percentile to compare, e.g. ESA p50), optional disposal manoeuvre (target
  perigee or Δv).
- **Method.** Orbit-averaged Gauss equations for a and e under tangential drag (as
  `analysis/00_baseline_check.py`), with a semi-analytic King-Hele option; ensemble over
  solar activity and B (log-normal); outputs lifetime percentiles, compliance class, and the
  Δv needed to reach a target lifetime (inverse problem, bisection on perigee).
- **Validation benchmarks (open, citable).**
  1. Analytic limit: for an exponential atmosphere with constant scale height the circular
     lifetime has the closed form t = H·B/(ρ₀√(μa₀))·(1 − e^{−Δh/H}) (derivation in D1 §7.3.3);
     the tool must match it to 0.5 %.
  2. EOSAT-1 baseline (this volume): 4.95 / 14.15 yr natural, 1.46 / 4.17 yr after disposal,
     34.32 m/s (NUMBERS.md H1–H3) — regression test.
  3. Observed decay of a real CubeSat from public element sets (CelesTrak/Space-Track
     history, aggregates only): fitted B and predicted vs actual re-entry date. The object is
     to be chosen with O3 (open question 2); until then this benchmark is pending.
  4. Cross-check against Orrery's `drag.integrate_decay` on the same inputs.
- **Chapters.** 3, 5, 6, 10, 15; Appendix C.

### T2 `tools/demise/` — re-entry demise screening and casualty area (P2)

- **Purpose.** Screen which EOSAT-1 parts could survive re-entry and compute the casualty
  area and expectation for Chapter 8, in the object-oriented way of DAS and DRAMA/SARA
  (those tools are free but need registration; the C2O tool is a transparent teaching
  version that points readers to them for compliance work).
- **Inputs (YAML).** Component list (shape: sphere, cylinder, box, plate; dimensions; mass;
  material from a small open property table; parent), break-up altitude (default 78 km per
  ESSBHBU003), entry state, inclination.
- **Method.** Lumped-mass heating along a ballistic entry from the break-up altitude
  (stagnation-point heat flux, shape factors), ablation when the melt enthalpy is exceeded;
  survivors' casualty area A_c = Σ(√0.36 + √A_i)² (ESSBSTU004 definition); casualty
  expectation with latitude-band population weights (Orrery's `risk.ground.casualty` for the
  weights).
- **Validation benchmarks.** (1) ESSBHBU003 thresholds: aluminium parts below ~20 kg demise,
  steel flywheels above ~1 kg and magnetorquer cores above ~1.5 kg may survive; the tool must
  reproduce those verdicts for the handbook's example classes. (2) Energy-balance limiting
  case: a solid aluminium sphere's demise altitude vs diameter computed by hand. (3) A
  published open DAS or DRAMA comparison case is still to be found (SOURCES.md "still to
  verify"); without it the tool is labelled a screening tool.
- **Chapters.** 8; Appendix C.

### T3 `tools/footprint/` — area-time product, environmental index and SSR self-assessment (P2)

- **Purpose.** Put a number on a mission's use of the orbital environment (Chapter 10) and a
  structured, explicitly unofficial self-assessment against the published SSR framework
  (Chapter 14).
- **Inputs (YAML).** Mission profile (orbit, area, mass, active phase, disposal plan and its
  probability, CA capability, data-sharing answers, standards applied), environment density
  by shell (from Orrery), verifiability level of each answer.
- **Method.** (a) Area-time product and expected collisions with objects above a size
  (flux × area × time) over the mission and decay; (b) a simplified environmental index in the
  spirit of Letizia2019/SSR2021: probability of fragmentation × consequence (affected
  population by shell) × time, normalised to a reference mission that meets a 25-year rule;
  (c) SSR scoring with the module weights and verifiability factors published in SSR2021.
- **Validation benchmarks.** (1) Hand-checked EOSAT-1 area-time products (NUMBERS.md H6).
  (2) The SSR2021 weights (50/15/15/15/5) and verifiability factors (0.5/0.6/0.8/1.0) as unit
  tests. (3) Collision expectation checked against Orrery's shell model for the same orbit.
  The index is not ESA's health index and must say so.
- **Chapters.** 10, 14, 15.

### T4 `tools/brightness/` — apparent magnitude of a small satellite (P3)

- **Purpose.** Estimate EOSAT-1's visual magnitude over a ground observatory and compare it
  with the DQSCRP17 recommendation (6.92 Vmag at 513 km).
- **Inputs (YAML).** Facet model (areas and normals from geometry.yaml; diffuse reflectance
  from tcs.yaml α; specular fraction, X-8), attitude law, orbit, observer site.
- **Method.** Sum of Lambertian and specular facet contributions with phase angle and range;
  magnitude relative to the Sun's −26.74 Vmag; time series over passes using `sim` geometry.
- **Validation benchmarks.** (1) Analytic diffuse sphere and flat plate phase functions.
  (2) An open measured-brightness dataset of a satellite of known geometry, still to be
  chosen (SOURCES.md "still to verify"). Until (2) exists the tool is a screening estimate.
- **Chapters.** 11.

### T5 `tools/lca_screen/` — screening life-cycle assessment with open data (P3)

- **Purpose.** A transparent screening LCA of EOSAT-1 (launch share, propellant, a
  manufacturing estimate by mass class, operations energy, re-entry deposition) that a student
  can rerun without a commercial inventory database.
- **Inputs (YAML).** Bill of materials by mass class; launch allocation (X-9); propellant;
  ground-segment energy use; emission factors with their sources.
- **Method.** Process-based screening per the ESALCAHB structure (goal and scope, inventory,
  impact assessment, interpretation); open emission factors only; every factor carries its
  source; uncertainty as ranges.
- **Validation benchmarks.** (1) Reproduce per-launch emissions for one vehicle from
  Barker2024's open dataset. (2) Mass-balance check (inventory mass = BOM mass).
- **Chapters.** 12, 15. Depends on open question 5 (no open inventory database).

## 3. Analysis scripts (volume-local, `analysis/`)

| Script | Produces | Chapters | Status |
|---|---|---|---|
| `00_baseline_check.py` | H1–H6, S1 (NUMBERS.md) | all | **written and run 2026-12-01** |
| `01_population_shells.py` | Spatial density and flux at 513 km from DISCOS/Orrery aggregates | 2, 10 | planned |
| `03_lifetime_uncertainty.py` | Lifetime percentiles vs solar-activity scenario; NRLMSIS reproduction of prop.yaml's 4.7/33/7.2 yr | 3 | planned (needs `pymsis` or T1) |
| `04_rules_matrix.py` | Compliance matrix of EOSAT-1 against IADC, ISO/ECSS, ESA, FCC, ISED | 4, 5 | planned |
| `06_disposal_trade.py` | Δv vs target lifetime; drag-sail area vs lifetime; reliability of disposal chain | 6 | planned |
| `07_passivation.py` | Stored energies: propellant, pressurant (PV), battery, wheels; discharge time | 7 | planned |
| `08_demise_screen.py` | Survivor list and casualty area (uses T2 when built) | 8 | planned |
| `09_collision.py` | Lifetime collision expectation; Pc of a sample conjunction; CAM Δv | 9 | planned |
| `10_footprint.py` | Area-time product, index vs disposal options; constellation scaling | 10 | planned |
| `11_brightness.py` | EOSAT-1 magnitude vs 6.92 Vmag (uses T4 when built) | 11 | planned |
| `12_lca_screen.py` | Screening LCA (uses T5 when built) | 12 | planned |
| `14_ssr_self_assessment.py` | Unofficial SSR score for EOSAT-1 | 14 | planned |

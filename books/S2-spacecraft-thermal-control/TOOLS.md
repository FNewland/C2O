# S2 — tools

What *Spacecraft Thermal Control* needs from software: the simulator capabilities it reuses, and the new C2O
tools it proposes. `tools/TOOL_MAP.md` does not yet exist (only `tools/LICENSE` is present), so ownership below is
proposed and must be confirmed by the editor before any tool is built. No tool is built in this pass.

## 1. Existing capabilities in `sim/` (and `design/`)

| Module | What it does | Used in |
|---|---|---|
| `sim/packages/smo-simulator/src/smo_simulator/models/thermal_network.py` | The EOSAT-1 lumped-parameter network: node equations with conduction, internal radiation as (εA)_eff σ(T_j⁴ − T_i⁴), external surfaces with attitude-dependent sun, albedo and Earth IR; closed-form flat-plate Earth view factor `plate_earth_view_factor`, orientation average `tumbling_earth_view_factor`; explicit Euler sub-stepped to 0.4 × the smallest node time constant; energy accounting | Ch. 4, 6, 11, 12, 14, 15; App. D |
| `sim/packages/smo-simulator/src/smo_simulator/models/tcs_basic.py` | Heaters and thermostats (battery, OBC, catbed), heater duty telemetry, dissipation map from the EPS lines, FPA controlled node and cooler model `_fpa_achievable_lift_k`, `cold_soak` failure, events and limits | Ch. 9, 10, 12, 15 |
| `sim/packages/smo-common/src/smo_common/orbit/eclipse.py` | The single eclipse authority: conical umbra and finite-disc penumbra, `sun_fraction` | Ch. 2 |
| `sim/packages/smo-common/src/smo_common/orbit/propagator.py` | SGP4 propagation, Sun vector, `solar_beta_deg` | Ch. 2 |
| `sim/tools/power_budget.py` | Annual β sweep and eclipse fraction; EOL power profiles (the source of O1's β and eclipse numbers) | Ch. 2, 9, 11 |
| `docs/plan_2026-11/obc_thermal/thermal_network_runs.py` | Headless engine runs of the OBC thermal cases (nominal, safe, load shed, cold season, hot, cold soak) | Ch. 12 (first worked case), Ch. 14 (synthetic "flight" data) |
| `sim/tests/test_simulator/test_thermal_network.py` | Unit tests: adiabatic conservation, radiator steady state, view-factor closed forms and sphere average, eclipse cooling, heater recovery, sub-stepping | App. C (cross-validation reference) |
| `design/packages/spacecdf-server/src/spacecdf_server/services/thermal_network.py`, `thermal_transient.py`, `thermal_model.py`; `design/packages/spacecdf-common/src/spacecdf_common/physics/thermal.py` | SpaceCDF's own design-phase thermal solvers (single node, small network, transient) | Ch. 6 (contrast only) |

Observation for the editor: SpaceCDF's network solver radiates Earth-facing nodes to a fixed 250 K "Earth sink"
(`EARTH_FACING_SINK_K`), a different physical model from the simulator's absorbed-flux formulation. A student moving
from D1 (SpaceCDF) to S2 (simulator) meets two models of the same spacecraft. The new tool below follows the
simulator's formulation; aligning SpaceCDF is outside this volume.

## 2. New C2O tools proposed

All MIT-licensed small Python packages in `tools/<name>/`, with README, CLI, YAML inputs and tests that reproduce the
benchmarks named. Inputs reuse the `network:` block schema of `tcs.yaml`, so the EOSAT-1 configuration loads without
translation and the book's results can be compared with the simulator node by node.

### 2.1 `tools/thermnet/` — lumped-parameter thermal network solver

- **Purpose.** Steady-state and transient solution of spacecraft thermal networks for design and analysis cases
  (hot, cold, safe, survival), heater sizing and duty-cycle prediction, sensitivity and Monte Carlo, and
  test-model correlation statistics.
- **Inputs (YAML).** Nodes (C or m·c_p), conductors G_ij, radiative couplings (εA)_ij or Gebhart factors from
  `viewfactor`, external surfaces (normal, area, coatings α/ε per BOL/EOL), dissipation schedule per mode, heaters
  (power, thermostat on/off, controlled node), orbit (altitude, β or TLE, attitude law), environment case
  (S, albedo, OLR, averaging time).
- **Method.** Orbit module: β, cylindrical and conical shadow, per-face sun, albedo and IR with the flat-plate view
  factor (and the solar-zenith albedo correction as an option). Steady state: Newton–Raphson on the nonlinear
  balance with an analytic Jacobian (4σεAT³ terms). Transient: implicit BDF/Radau via `scipy.integrate.solve_ivp`
  for stiff networks, and an explicit Euler mode with the simulator's sub-stepping rule for like-for-like comparison;
  thermostat events by root-finding. Periodic steady state by orbit-to-orbit iteration. Heater sizing: required
  power for a target minimum temperature, authority P/G, duty cycle against the 70 % rule. Correlation: mean error,
  σ, and heater-duty error against test data (GEVS §2.6.4.5 criteria); parameter adjustment by least squares on a
  chosen parameter set.
- **Validation benchmarks (open, citable).**
  1. Single isothermal node in sunlight and eclipse: closed-form equilibrium T⁴ = Q/(σεA) and the exact
     radiative cooling solution t(T) (derived in App. B).
  2. Two parallel plates, radiative exchange 1/(1/ε₁ + 1/ε₂ − 1) and an N-shield stack (ECSS-E-HB-31-01 Parts 1, 7).
  3. One-dimensional slab transient against the analytic series solution, discretised into k nodes, showing
     convergence with node count (ECSS-E-HB-31-01 Part 4).
  4. Flat-plate Earth view factor against quadrature and the sphere average (as `00_baseline_check.py` H2).
  5. Lockheed layer-density MLI correlation of NASA-CR-134477 for blanket heat flux.
  6. The EOSAT-1 network itself against the simulator: every node's orbit-average and min/max within 0.5 K for the
     §8.1 cases of OBC_THERMAL_ANALYSIS.md, and the energy-closure test of `test_thermal_network.py`.
  7. Correlation statistics reproduced on a synthetic data set with known errors.
- **Chapters.** 2, 6, 7, 8, 9, 11, 12, 13, 14; App. C (validation cases), App. D (EOSAT-1 model).

### 2.2 `tools/viewfactor/` — configuration factors and radiative couplings

- **Purpose.** View factors and radiative couplings that the simulator approximates: internal enclosure exchange
  (replacing hand-set (εA)_eff), wing–body shadowing and exchange, radiator views, and Gebhart factors for grey
  enclosures.
- **Inputs.** Rectangular surfaces (the CubeSat is boxes and plates) with ε and α; or a simple mesh.
- **Method.** Analytic catalogue for parallel and perpendicular rectangles and plate–sphere; Monte Carlo ray tracing
  for arbitrary geometry with reciprocity and enclosure-sum checks; Gebhart factors by matrix inversion; output as
  (εA)_eff couplings for `thermnet` or `tcs.yaml`.
- **Validation benchmarks.** Howell's catalogue cases (parallel and perpendicular rectangles, differential element
  to sphere); ECSS-E-HB-31-01 Part 1 examples; reciprocity and summation rules; Monte Carlo convergence as 1/√N.
- **Chapters.** 4, 6, 8, 14.

### 2.3 Ownership questions

- The orbit-environment module inside `thermnet` overlaps with what D3 (*Space Environment*) and S3 (*Power*) need
  (β, eclipse, solar flux). Proposed: S2 owns the thermal-flux module; β and shadow geometry call the simulator's
  `smo_common.orbit` where possible, so there is still one eclipse authority.
- V1 (*Assembly, Integration and Test*) will want the correlation module for its test chapters; proposed that S2
  owns it and V1 uses it.

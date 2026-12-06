# S5 — Tools

> **2026-12-04.** The EOSAT-1 propulsion examples now use the iodine thruster; `tools/dvbud` carries the electric system with arc losses and the former S5 monopropellant cases as `s5_former_monoprop_*.yaml`. The chapter scripts hold the former module's values in `analysis/ch09_common.py`.

What the volume needs from software. Existing simulator capabilities are used and documented, not
rebuilt. New tools go in `C2O/tools/<name>/` as small MIT-licensed Python packages (README, CLI, YAML
inputs, tests that reproduce an open benchmark), per the drafting brief §8. `tools/TOOL_MAP.md` does not
exist yet (only `tools/LICENSE`), so ownership below is a proposal for the editor.

## 1. Existing capabilities in `sim/`

| Capability | Module (path under `sim/packages/`) | What the volume uses it for | Chapters |
|---|---|---|---|
| SGP4 propagation of the EOSAT-1 TLE, ECI/ECEF/LLA conversion, look angles | `smo-common/src/smo_common/orbit/propagator.py` (`OrbitPropagator.propagate_to`, `_eci_to_ecef`, `_eci_to_lla`, `_look_angles`) | Ch 2 frames example; Ch 8 SGP4 behaviour and limits | 2, 8 |
| Impulsive Δv applied by a six-parameter SGP4 differential correction (TLE re-fit, residual guards, `epoch_version`) | `propagator.py` (`apply_delta_v`, `_fit_satrec`, `DeltaVFitError`) | Ch 8 worked example on fitting mean elements; Ch 9 "how the simulator models a burn" | 8, 9 |
| Contact windows and pass statistics | `propagator.py` (`contact_windows`, `station_geometry_at`); `sim/tools/pass_gap_analysis.py` | Ch 6 tracking geometry for ranging; Ch 11 commitment-point timing | 6, 11 |
| Eclipse prediction (umbra transitions) | `smo-common/src/smo_common/orbit/eclipse.py`; `propagator.next_eclipse_transition` | Ch 4 β-angle and eclipse; Ch 9 daylight-burn constraint | 4, 9 |
| Propulsion model: isothermal blowdown, Isp(P), F(P), two-step arming, interlocks, aborts, attitude coupling, thrust-offset torque | `smo-simulator/src/smo_simulator/models/prop_basic.py` with `configs/eosat1/subsystems/prop.yaml` | Ch 13 blowdown worked example; Ch 9 burn execution; Ch 16 inhibits | 9, 13, 16 |
| GPS receiver model (PVT with PDOP-scaled noise, fix states, TTFF) | `smo-simulator/src/smo_simulator/models/aocs_basic.py` (`_publish_gps_pvt`, `_tick_gyro_and_gps`) | Ch 6 GNSS measurement model; Ch 7 OD from simulator telemetry (HK SID GPS_NAV, 0x0231–0x0236) | 6, 7 |
| Manoeuvre planning activity (preheat, arm, burn, post-burn OD; daylight constraint) | `smo-planner` with `configs/eosat1/planning/activity_types.yaml` (`orbit_manoeuvre`) | Ch 9 and 10: the manoeuvre timeline; handover to O1 cards NOM-004/NOM-013/NOM-014 | 9, 10, 15 |
| Orbit state to telecommand | `sim/tools/orbit_tools.py` | Ch 8: uploading an orbit to the on-board propagator | 8 |
| β-angle and eclipse over a year | `sim/tools/power_budget.py --profile all` | Ch 4 (reuses NUMBER_LOG values) | 4 |

Limits the book states rather than hides (from `prop.yaml` "OUT OF SCOPE"): single thruster, no plane
changes, no closed-loop orbit control, CAM as a scripted input with no real screening, no slosh. The SGP4
orbit has no explicit force model, so drag-decay and perturbation studies use tools/orbitdyn below.

## 2. New C2O tools

### 2.1 `tools/orbitdyn/` — numerical orbit propagator (S5 owns)

- **Purpose.** Cowell propagation with selectable forces, for perturbation, decay, manoeuvre and OD truth
  generation; Gauss variational equations for mean-element rates.
- **Inputs (YAML).** Initial state (Cartesian, Keplerian or TLE via sgp4), epoch, spacecraft (mass, C_D,
  drag area, C_R, SRP area), force-model switches (J₂…J_n zonal/tesseral to degree 8 from an open
  coefficient file, drag with exponential or NRLMSIS 2.x density, SRP with cylindrical shadow, Sun/Moon
  point masses from low-precision analytic ephemerides), integrator tolerances, output steps and frames.
- **Method.** scipy DOP853 on the equations of motion; frames GCRF/TEME/ITRF via the conversions already in
  `smo_common` (UT1 ≈ UTC, polar motion ignored, stated); impulsive and finite burns as events.
- **Validation benchmarks (open).** (a) Two-body energy and angular-momentum conservation to 1e-10 over
  100 orbits; (b) J₂ secular node and perigee rates against the closed-form expressions (Ch 3);
  (c) identical scenario run in GMAT ([GMAT-SW]) with the same force model, agreement within 1 m over
  1 day without drag; (d) SGP4 verification cases of [VALLADO-2006] reproduced through the sgp4 path.
- **Chapters.** 3, 4, 5, 7, 9, 10, 11, 15; Appendix C.

### 2.2 `tools/odkit/` — orbit determination (S5 owns)

- **Purpose.** Batch weighted least squares and an extended Kalman filter for GNSS PVT, two-way range,
  range-rate and angle measurements; covariance analysis; consistency tests.
- **Inputs.** Measurement files in CCSDS TDM ([CCSDS-TDM]) or a CSV of simulator telemetry
  (0x0231–0x0236, 0x0509); station list from `orbit.yaml`; a priori state and covariance; noise and process
  noise models; estimated parameters (state, C_D or B, station bias).
- **Method.** Batch: Gauss–Newton with the state-transition matrix from tools/orbitdyn variational equations;
  EKF: state and covariance propagation with SNC/DMC process noise per [NAV-BP]; outputs residuals,
  covariance, NEES/NIS statistics, and an OEM ([CCSDS-ODM]).
- **Validation benchmarks (open).** (a) Simulated truth from tools/orbitdyn: estimated errors consistent with
  the covariance (NEES within the χ² bounds) per [NAV-BP]; (b) the same tracking file processed in GMAT's
  estimator ([GMAT-SW]) with matching models, solutions within 1σ; (c) recovery of the sim's GPS noise
  level (9 m, 0.09 m/s) from simulator telemetry.
- **Chapters.** 6, 7, 8; Appendix C.

### 2.3 `tools/deltav/` — Δv budget, propellant and burn planning (S5 owns)

- **Purpose.** Δv budgets with ECSS-style margin lines, rocket-equation and blowdown propellant use burn by
  burn, burn duration and impulse-bit checks, along-track CAM sizing, Hohmann/perigee-lowering burns.
- **Inputs.** Spacecraft masses; propulsion description in the `prop.yaml` schema (tank volume, pressures,
  Isp(P), F(P)); list of manoeuvres (type, Δv or target orbit, date); margin policy.
- **Method.** Closed-form manoeuvre Δv; isothermal blowdown integration as `prop_basic`; margin roll-up in
  the order prop.yaml uses (5 % on the subtotal, 10 % reserve on the sum).
- **Validation benchmarks (open).** (a) Reproduces prop.yaml's 66.9/65.8 m/s capability and 64.1 m/s
  requirement (NUMBERS H2, H5); (b) D1 Ch 7 deorbit (600 → 200 km, 112 m/s) and Hohmann LEO–GEO
  (3.85 km/s), themselves checked in D1 Part V; (c) total impulse of the [BUSEK-BGTX5] and [ENPULSION-NANO]
  datasheets from their Isp and propellant load.
- **Chapters.** 9, 10, 11, 12, 13, 15; Appendix C. Possibly reused by D1/SpaceCDF's propulsion seat.

### 2.4 `tools/lifetime/` — orbital lifetime and disposal compliance (shared with D3 and L2; proposed S5 lead)

- **Purpose.** Orbit-averaged decay of a and e under drag with solar-cycle density, natural and post-burn
  lifetime, drag-sail sizing for a target lifetime, compliance report against the 5-year (FCC, ISED) and
  25-year (IADC) rules.
- **Inputs.** Initial orbit; mass and drag area (with sail option); C_D; density model (exponential,
  NRLMSIS 2.x via pymsis with an F10.7/Ap scenario file); solar-cycle scenarios (mean, low, sustained low);
  rule set.
- **Method.** Orbit-averaged Gauss equations (King-Hele-type averaging of tangential drag) integrated to
  120 km; Monte Carlo over C_D, area and solar activity for a lifetime band.
- **Validation benchmarks (open).** (a) CanX-7 flight: 3.6 kg, ~4 m², ~700 km SSO, sail deployed May 2017,
  re-entry April 2022 ([SST-SOA-13]); (b) prop.yaml's 5.0 yr (mean) and 14.2 yr (solar minimum) from 513 km
  with B = 77.9 kg/m² and its stated density scaling; (c) NASA DAS 3.2.7 ([DAS]) post-mission lifetime for
  the same inputs, run by the author (DAS needs a usage agreement), and ESA DRAMA ([ESA-SDUP]) as an
  alternative.
- **Licence note.** NRLMSIS 2.x source is NRL non-commercial ([PYMSIS]); the tool must download it at run
  time, not vendor it, and fall back to the exponential model.
- **Chapters.** 5, 10, 15; Appendix C. D3 (environment) and L2 (sustainability) call it.

### 2.5 Conjunction analysis — reuse `orrery/` (O3) rather than a new tool

- **Purpose.** Pc for a CDM (2D short-encounter), CAM trade (Pc after a burn against Δv and lead time).
- **Plan.** Use Orrery's Pc implementation if its interface fits (Orrery is not in `C2O/orrery/` on this
  disk; O3's brief places it at a separate path). If not, add a small `tools/deltav/cam.py` that only
  computes the post-burn miss vector and calls Orrery for Pc. Validation: the test cases shipped with
  [CARA-SDK].
- **Chapters.** 11.

## 3. Figures and analysis scripts (all in this volume)

Every figure script goes in `figures/scripts/fig_s5_<ch>_<n>_<slug>.py` and every number in
`analysis/NN_<topic>.py`; PLAN.md lists them per chapter. They import the tools above once those exist;
until then the scripts carry their own minimal implementations and the tools absorb them.

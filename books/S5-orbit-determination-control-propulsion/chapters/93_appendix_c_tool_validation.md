# Appendix C — Tool validation cases

TOOLS.md proposes four C2O tools for this volume: `tools/orbitdyn` (numerical propagation), `tools/odkit` (orbit determination), `tools/deltav` (Δv budgets, propellant and burn planning) and `tools/lifetime` (orbital lifetime and disposal compliance, shared with D3 and L2), with conjunction Pc reused from Orrery (O3). At the time of this edition none of the four is built (`tools/TOOL_MAP.md` lists them as planned), and Orrery is not on disk. The chapters therefore compute with their own scripts in `analysis/`, which are the seeds of the tools. This appendix records, for each tool, the benchmarks TOOLS.md requires, what the stand-in scripts have already achieved against them, and what remains for the tool. When a tool is built, its `validate --report md` output replaces the corresponding table here (`tools/TOOL_MAP.md` §1, principle 6).

The shared core `tools/c2o_core` exists and is used for constants, the Sun-synchronous formula, β angle and eclipse (Chapter 4) and the figure style.

## C.1 tools/orbitdyn — numerical orbit propagator

Stand-in: `analysis/ch03_forces.py` (Cowell, DOP853, zonal $J_2$–$J_4$ from EGM96, exponential drag about a reference density, cannonball SRP with cylindrical shadow, Sun and Moon point masses from low-precision series) and `analysis/ch07_odlib.py` (the same forces with a co-rotating atmosphere and variational equations).

**Table C.1** — orbitdyn benchmarks.

| Benchmark (TOOLS.md) | Tolerance | Stand-in result | Where | Status |
|---|---|---|---|---|
| (a) Two-body energy and angular momentum over 100 orbits | 10⁻¹⁰ relative | DOP853 energy drift 2.8 × 10⁻¹³ over 10 orbits; RK4 energy error scales as $h^5$ per doubling (ratio 32.0) | Ch 2, Ch 3 self-test | met over 10 orbits; 100-orbit run for the tool |
| (b) $J_2$ secular node and perigee rates against closed form | 0.1 % | Cowell $J_2$-only node rate between the Keplerian and Brouwer closed forms; $J_4$ node term closed form against Cowell 0.04 % | Ch 3, Worked example 3.1 | met |
| (c) Same scenario in GMAT, no drag, 1 day | 1 m | not run (GMAT not installed in this pass) | – | open |
| (d) SGP4 verification cases of [VALLADO-2006] through the sgp4 path | as published | the sgp4 2.27 package used by the scripts ships and passes those cases [SGP4-PY]; not re-run here | Ch 8 | to be re-run in the tool's tests |
| Acceleration against potential gradient | – | 5 × 10⁻⁹ m/s² | Ch 7 library check | met |
| State-transition matrix against finite differences | – | 4.4 × 10⁻⁹ relative | Ch 7 library check | met |
| Low-thrust tangential spiral against Edelbaum | – | relative difference −3.9 × 10⁻⁸ over 10 days | Ch 14, Worked example 14.1 | met |
| Frame conversion TEME → ITRF against astropy | – | 12.5 m (polar motion and UT1−UTC, neglected by design) | Ch 2, Worked example 2.2 | explained |

Remaining for the tool: tesseral harmonics to degree 8 (the stand-in has zonal terms only, Chapter 3), NRLMSIS density via the user's local pymsis installation, finite burns as events, and the GMAT comparison.

## C.2 tools/odkit — orbit determination

Stand-in: `analysis/ch07_odlib.py` with `ch07_batch_gps.py`, `ch07_ekf_gps.py`, `ch07_range_only.py`, `ch07_burn_calibration.py` and `ch07_covariance.py`.

**Table C.2** — odkit benchmarks.

| Benchmark (TOOLS.md) | Tolerance | Stand-in result | Where | Status |
|---|---|---|---|---|
| (a) Simulated truth: errors consistent with covariance, NEES within χ² bounds | NEES in bounds | with numerical truth and tuned process noise the mean NEES falls inside the 25-run bounds (4.72–7.43) for the higher process-noise settings; with SGP4 truth the formal covariance is 18.5 times optimistic, which the chapter explains | Ch 7, Worked examples 7.1–7.2 | met for numerical truth; SGP4 case is a teaching point |
| (b) Same tracking file in GMAT's estimator, solutions within 1σ | 1σ | not run | – | open |
| (c) Recovery of the simulator's GPS noise (9 m, 0.09 m/s) | – | simulator noise model re-implemented exactly; post-fit residuals consistent with it | Ch 6, Ch 7 | met with the re-implementation; a committed simulator telemetry export remains to be processed |
| Burn calibration: recover a 0.85 m/s burn and its scale factor from OD | – | recovered within 1σ (Chapter 7, Worked example 7.5) | Ch 7 | met |

Remaining: CCSDS TDM input [CCSDS-TDM], OEM output with covariance (Chapter 8 writes one by script), and the GMAT comparison.

## C.3 tools/deltav — Δv budgets, propellant and burn planning

Stand-in: `analysis/ch09_common.py` (configuration reader, iodine-baseline arc helpers, and the former module's blowdown model with its values held in FORMER_MONOPROP) with `ch09_*`, `ch10_budget.py`, `ch12_rocket_eq.py`, `ch13_blowdown.py` and `ch15_disposal.py`. The shared tool now exists as `tools/dvbud`, which carries the electric system with arc losses for EOSAT-1 and the former S5 cases as `s5_former_monoprop_*.yaml`.

**Table C.3** — deltav benchmarks.

| Benchmark (TOOLS.md) | Tolerance | Stand-in result | Where | Status |
|---|---|---|---|---|
| (a) `prop.yaml` iodine budget: requirement 65.76 m/s as arcs, capability 354 m/s, 848 arcs, 814 N s, 283 h | rounding | 65.76 m/s; 354.3 m/s; 847.9 arcs; 814.0 N s; 282.6 h | Ch 10 | met |
| (a′) Former module: capability 66.9 / 65.8 m/s and requirement 64.1 m/s | rounding | 66.88 / 65.79 m/s; 64.14 m/s; margins +2.74 / +1.64 m/s against the former configuration's rounded +2.8 / +1.7 | Ch 10, Ch 12, Ch 13 | met |
| Arc efficiency of a 20-min arc, closed form against integration | 10⁻⁵ | 0.964251 / 0.964252 (apsis), 0.928503 / 0.928502 (eccentricity) | Ch 9 | met |
| (b) D1 deorbit (600 → 200 km, 112 m/s) and Hohmann LEO–GEO (3.85 km/s) | as D1 | the perigee-lowering formula reproduces the configuration's disposal (34.32 m/s), its 459-arc campaign and the former six-burn split; the D1 cases are not yet run | Ch 9, Ch 15 | partly met |
| (c) Total impulse of the BGT-X5 and NANO R3 from their Isp and propellant | – | Δv from rated impulse on 12.4 kg: BGT-X5 46.0 m/s, NANO R3 431 m/s, identical in Chapters 12 and 13 by independent scripts | Ch 12, Ch 13 | met |
| Former module: blowdown end pressure 9.33 bar and firing time 4055 s | – | reproduced | Ch 13, Worked example 13.1 | met |
| Along-track CAM sizing (3Δv·t) against integration | – | 500.008 m two-body, 498.17 m with $J_2$, for 29.4 mm/s | Ch 11 | met |
| Finite-burn loss of the former 32 s burn (former `prop.yaml` 0.005 %) | – | reproduced for inertially fixed thrust; zero for velocity-tracking thrust | Ch 9 | met, with explanation |

Remaining: the D1 benchmarks, the inertially fixed retrograde arc (finding S5-DR-17) as a `dvbud` case, and a cycle and firing-hour budget alongside the Δv budget. The unusable-propellant line (former finding S5-DR-08) and the thrust-offset momentum (former S5-DR-10) closed with the change of propulsion.

## C.4 tools/lifetime — orbital lifetime and disposal compliance

Stand-in: `analysis/ch05_lifetime.py`, `ch05_lifetime_band.py`, `ch15_disposal.py` and `ch15_sail_sizing.py`, with the NRLMSIS 2.1 global-mean table and solar-cycle model of the MIT-licensed `spacecdf-common` disposal module, and pymsis for independent density checks.

**Table C.4** — lifetime benchmarks.

| Benchmark (TOOLS.md) | Tolerance | Stand-in result | Where | Status |
|---|---|---|---|---|
| (a) CanX-7: 3.6 kg, ~4 m², ~700 km, May 2017 to April 2022 (4.92 years) | not set | calibrated factor 0.38: 4.76–5.04 years from 690–710 km (a reproduction, since the factor was calibrated on this flight); tumbling factor 0.5 (independent): 4.39–4.73 years, 4–11 % short | Ch 15, Worked example 15.4 | reproduced; independent agreement within 11 % |
| (b) `prop.yaml` 5.0 / 14.2 years from 513 km, B = 77.9 kg/m², its density scaling | rounding | 4.95 / 14.15 years; the configuration's 450 km figures also reproduced (1.67 / 4.76) | Ch 5 | met |
| (b′) `prop.yaml` disposal residual life 1.5 / 4.2 years | rounding | 1.46 / 4.18 years | Ch 5, Ch 15 | met |
| (b″) `prop.yaml` NRLMSIS cross-checks (4.7 years at F10.7 140; 33 years sustained F10.7 70; 7.2 years disposal at F10.7 70) | – | 5.45, 29.2 and 6.59 years | Ch 5, Ch 15 | not reproduced; the configuration does not state its averaging and Ap (Chapter 5) |
| (c) NASA DAS 3.2.7 and ESA DRAMA for the same inputs | to be agreed | not run (DAS needs a usage agreement, DRAMA a portal registration) | Ch 15 | open, for the author |
| Density: global mean against an independent pymsis run | – | ratios 0.972 / 0.991 / 0.997 at F10.7 70 / 140 / 200, 513 km | Ch 5 | met |
| Eccentric integrator, circular limit | – | 4.96 against 4.95 years; 14.16 against 14.15 years | Ch 15 | met |

Remaining: Monte Carlo over $C_D$, area and solar activity (Chapter 5 has a script), ISED and FCC rule reports, and the NRL licence handling required by TOOLS.md (the tool must call the user's own pymsis installation and may not vendor NRLMSIS).

## C.5 Conjunction Pc

Stand-in: `analysis/ch11_pc.py` (two-dimensional Pc by quadrature, small-HBR form and Monte Carlo) and `ch11_cam_sizing.py`.

**Table C.5** — Pc benchmarks.

| Benchmark | Stand-in result | Status |
|---|---|---|
| Isotropic covariance against the Rice series | quadrature $9.13582 \times 10^{-6}$ against series $9.13582 \times 10^{-6}$ | met |
| Synthetic CDM, three methods | quadrature $2.446 \times 10^{-4}$, small-HBR $2.447 \times 10^{-4}$, Monte Carlo $(2.46 \pm 0.08) \times 10^{-4}$ | met |
| [CARA-SDK] test cases | not run (MATLAB; to be ported or run by the author) | open |
| Orrery Pc implementation | not on disk | open |

## C.6 What the validation does not cover

Three classes of result in the volume rest on assumptions that no tool benchmark can close, and the chapters flag each: the density forecast (a model choice, Chapters 5 and 15), hardware performance (hot-fire and thermal-vacuum test, Chapters 12, 13 and 16) and reliability (D4). A tool that passes every benchmark above still needs its inputs justified case by case.

# Appendix C — The C2O thermal tools: user guide and validation cases

The volume plan proposes two C2O tools for thermal work (TOOLS.md): `tools/thermnet`, a lumped-parameter network solver with orbit heat loads, heater sizing and test-model correlation, and `tools/viewfactor`, for configuration factors and radiative couplings. Neither had been built when this edition was drafted. The shared core `tools/c2o_core` exists and is used by several chapters. This appendix therefore does three things: it describes what exists and how a reader runs it; it records the seven validation benchmarks of TOOLS.md with the results the book's own scripts obtained, which are the acceptance tests the tools will have to pass; and it says how the scripts are meant to become the tools.

## C.1 What exists

**Table C.1** — Software the book uses for thermal calculations.

| Component | Where | Licence | Used in | What it does |
|---|---|---|---|---|
| `c2o_core` | `tools/c2o_core/` | MIT | Ch. 1–4, figures | Constants with sources, read-only EOSAT-1 configuration loader, orbit geometry (β, eclipse fraction cylindrical and conical, flat-plate Earth view factor), series figure style |
| Book reference network solver | `analysis/ch06_network.py` | CC BY 4.0 with the book | Ch. 5–12 | Reads `tcs.yaml network:`, orbit fluxes with wing tracking and electrical extraction, Newton steady state, backward-Euler transient with thermostats, Radau check, comparison drive of the simulator's solver |
| Second network implementation | `analysis/ch13_netlib.py` | as above | Ch. 13–15, App. B, D | Compact explicit implementation of the same equations; chamber configuration (stowed wings, shroud, face heaters), tumbling attitude, environment sets, linearised Jacobian |
| Simulator test article | `analysis/ch14_simarticle.py` | as above (loads the GPL simulator module read-only at run time) | Ch. 14 | Uses `sim/.../thermal_network.py` as an independent code for synthetic test data |
| View-factor scripts | `analysis/ch04_viewfactors.py`, `ch04_internal_exchange.py`, `ch04_wing_body_vf.py` | as above | Ch. 4 | Catalogue cases, Monte Carlo ray tracing, radiosity and Gebhart solutions |
| Simulator thermal model | `sim/packages/smo-simulator/.../thermal_network.py`, `tcs_basic.py` | GPL-3.0 | Comparison only | The flying 16-node network and the heater, thermostat and cooler logic |

Every script runs with Python 3, NumPy, SciPy, PyYAML and Matplotlib, from the volume folder: `python3 analysis/<script>.py`. Each writes a JSON file of its results beside it, which the figure scripts and the number logs read. The scripts read `sim/configs/eosat1/` directly and never write to it.

The licence boundary of the tool map applies to the future tools: the MIT packages may not import the GPL simulator. The book's analysis scripts are not tools and are allowed to load the simulator's module as a separate code for comparison, which is how the code-to-code checks below were made.

## C.2 Validation benchmarks

The benchmarks are those listed in TOOLS.md §2.1 and §2.2. Each was run by the scripts named; the result is what the future tool must reproduce.

**Table C.2** — Network-solver benchmarks (`thermnet`).

| # | Benchmark | Reference value | Book result | Script |
|---|---|---|---|---|
| 1 | Isolated node cooling by radiation, C = 1000 J/K, εA = 0.1 m², 300 → 200 K | exact t(T): 5170.9 s (App. B.3) | 5171.0 s, explicit 0.5 s steps | `appB_checks.py` |
| 2a | Two parallel plates, ε = 0.03 each | 1/(1/ε₁ + 1/ε₂ − 1) = 0.015228 | 0.015228 | `appB_checks.py` |
| 2b | N-shield stack, N = 20, ε = 0.03 | 1/((N+1)(2/ε − 1)) = 7.2516 × 10⁻⁴ | 7.2516 × 10⁻⁴ (shield temperatures solved) | `appB_checks.py`; NUMBERS H7 |
| 3 | One-dimensional slab, adiabatic face, step at the other face | Exact series solution | Max error at first node 0.120 (1 node), 0.034 (2), 0.0091 (4), 0.0015 (10); order −1.99 | `ch06_slab_benchmark.py` |
| 4 | Flat-plate Earth view factor, 513 km | Closed form; sphere average | Nadir 0.856512 = 1/H²; 45° 0.632170; side 0.264748; quadrature agrees to < 10⁻⁶; sphere 0.3106 | `appB_checks.py`; NUMBERS H2 |
| 5 | MLI layer-density correlation, NASA-CR-134477 Eq. (4-14) | Lockheed correlation | 20 shields, 290/250 K: ε* = 1.28 × 10⁻³ at 20 layers/cm, 9.87 × 10⁻³ at 60 layers/cm | `ch07_mli.py` |
| 6a | EOSAT-1 network against the simulator's solver, identical inputs (transient) | Target 0.5 K on every node's mean, min, max | 0.26 K worst (wings); body nodes 0.07 K | `ch06_network.py` |
| 6b | EOSAT-1 network, second implementation against the simulator's solver, steady chamber cases | Agreement to solver tolerance | 3.6 × 10⁻¹² K, heater power 1.7 × 10⁻¹³ W | `ch14_correlation.py` |
| 6c | Energy closure | Stored energy change = net flow | 2.3 × 10⁻⁹ J on 1.68 MJ per orbit | `ch06_network.py` |
| 7 | Correlation statistics on synthetic data with known errors | Truth multipliers = 1; GEVS criteria | Mean −0.0005 K, σ 0.22 K, duty error 0.24 points; all twelve parameters within 2σ of truth | `ch14_correlation.py` |

**Table C.3** — View-factor benchmarks (`viewfactor`).

| Benchmark | Reference value | Book result | Script |
|---|---|---|---|
| Perpendicular unit squares sharing an edge, Monte Carlo | Closed form 0.20004 [HOWELL] | RMS error 0.033 (100 rays), 0.0055 (10⁴), 0.0012 (10⁵), 0.00029 (10⁶), following the binomial standard error | `ch04_viewfactors.py` |
| Reciprocity and enclosure summation | Exact identities | Rows of the 7 × 7 internal matrix sum to 1.0000 (panels) and 1.0005 (core, from reciprocity) | `ch04_internal_exchange.py` |
| Radiosity against Gebhart factors | Identical couplings | Agree to 5 × 10⁻⁵ m², the Monte Carlo noise in the core row | `ch04_internal_exchange.py` |

## C.3 User guide for the scripts as they stand

The network scripts share one input, the `network:` block of `tcs.yaml`, and one set of conventions:

- **Nodes, conductors, internal radiation, surfaces** are read as configured; Appendix D lists them.
- **Environment** is given as (S, albedo, OLR). Appendix A, Table A.3 lists the nominal, simulator and TM-based sets.
- **Attitude** is nadir pointing with the wings tracking the Sun about the body Y axis, or tumbling (orientation-averaged factors 1/4 for the Sun and (1 − cos ρ)/2 for the Earth).
- **Dissipation** is built from the EPS line loads and the dissipation map; each script states its loads in its docstring and in its number log.
- **Heaters** follow `tcs.yaml` thermostats; a heater can be forced on to simulate a stuck switch.
- **Chamber configuration** (Chapter 13) stows the wings (1.0 W/K contact, no external surface), replaces sunlight by face heaters at the orbit-average absorbed power and adds a black shroud at 100 K.

A typical session reproduces a chapter's numbers and then changes one input:

```
python3 analysis/ch13_netlib.py          # self-check against the simulator's nominal and hot cases
python3 analysis/ch13_test_levels.py     # Table 13.6 and 13.7
python3 analysis/ch15_fpa_duty.py        # Table 15.3
```

## C.4 From scripts to tools

The tool, when built, should take `ch06_network.py` as its reference design (its interfaces follow the TOOLS.md specification), add the chamber configuration and the correlation routines of Chapters 13 and 14, and adopt Tables C.2 and C.3 as its test suite, with tolerances: benchmarks 1, 2, 4 and 6b to 10⁻⁶ relative; benchmark 3 to the stated errors at 1, 2, 4 and 10 nodes; benchmark 5 to the correlation's own rounding; benchmark 6a to 0.5 K; benchmark 7 to the GEVS criteria with every parameter within 2σ. Until then, a reader who changes the EOSAT-1 configuration and reruns the scripts gets the book's numbers for the new configuration, which is the property the tools are meant to keep.

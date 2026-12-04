# c2o_powerbal validation cases

Run on 2026-12-04 with Python 3.13, numpy 2.5, scipy 1.18, sgp4 2.27: `pytest tools/powerbal/tests`
gives 57 passed. Section 1 and the method table in section 2 are the output of
`c2o-powerbal validate --report md` (a test checks that they are current).

Status column: **V** = source record looked up and confirmed on 2026-12-04; **C** = citation not
confirmed by an automated fetch (the DOI page refused it); **closed form** = no external source
needed; **consistency** = agreement with a number another C2O volume (D1, S3) or the simulator
already publishes. Most cases are consistency cases: the open external sources for these methods
are either the method definitions themselves (Tada 1982, Anspaugh 1996, Preger 2020) or
handbooks with no worked number the tool can reproduce. Section 5 lists what is still missing.

## 1. Benchmark files (`benchmarks/*.yaml`)

| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |
|---|---|---|---|---|---|
| JPL GaAs handbook worked interpolation in shield thickness, 13.9 mil between 12 and 20 mil | 1.34e+16 | 1.33818e+16 | ±0.5 % | pass | Anspaugh, B. E., GaAs Solar Cell Radiation Handbook, JPL Publication 96-9, 1996, p. 9-8 worked example (1.34e16 e/cm2) (V, 2026-12-04) <https://ntrs.nasa.gov/citations/19970010878> |
| Tumbling cube: mean projected area = surface / 4 (Cauchy), unit cube | 1.5 | 1.5 | ±0.01 % | pass | closed form: Cauchy's surface-area formula, mean projection of a convex body = S/4 (closed form, 2026-12-04) |
| D1 EOSat-3U array area (Step 4, theta 23 deg) | 0.0704 m2 | 0.0703916 m2 | ±5e-05 m2 | pass | Newland, F., Concurrent Spacecraft Design (open space book series D1, CC BY 4.0), ch. 9 §9.2 worked example 'EOSat-3U solar array'; books/D1-concurrent-spacecraft-design/chapters/09_power_and_thermal.md (0.0704 m2) (consistency, 2026-12-04) |
| D1 EOSat-3U battery energy, 4.5 W x 35.8 min, DoD 0.25, eta_dis 0.95 | 11.3 Wh | 11.3053 Wh | ±0.05 Wh | pass | Newland, F., Concurrent Spacecraft Design (open space book series D1, CC BY 4.0), ch. 9 §9.2 worked example battery sizing Step 1; books/D1-concurrent-spacecraft-design/chapters/09_power_and_thermal.md (11.3 Wh) (consistency, 2026-12-04) |
| D1 EOSat-3U array power at BOL (Step 3, (1-0.025)^3, 65 C) | 21.45 W | 21.4495 W | ±0.01 W | pass | Newland, F., Concurrent Spacecraft Design (open space book series D1, CC BY 4.0), ch. 9 §9.2 worked example 'EOSat-3U solar array'; books/D1-concurrent-spacecraft-design/chapters/09_power_and_thermal.md (21.45 W) (consistency, 2026-12-04) |
| D1 EOSat-3U array power at EOL (Step 2) | 18.49 W | 18.4831 W | ±0.01 W | pass | Newland, F., Concurrent Spacecraft Design (open space book series D1, CC BY 4.0), ch. 9 §9.2 worked example 'EOSat-3U solar array'; books/D1-concurrent-spacecraft-design/chapters/09_power_and_thermal.md (18.49 W) (consistency, 2026-12-04) |
| NMC cycle life at 30 % DoD from the D1 power-law fit (A 618, k 1.88) | 5900 | 5942.93 | ±2 % | pass | D1 §9.3.2 cycle-life table (~5 900 cycles at 30 % DoD), fit to Preger et al. (2020) (consistency, 2026-12-04) |
| EOSAT-1 orbit-average generation, BOL, longest-eclipse beta -20.62 deg, f 0.3698 | 51.998 W | 51.9984 W | ±0.005 W | pass | consistency with books/S3-spacecraft-power-systems NUMBERS.md H3.3 (52.0 W; closed form 51.998 W) (consistency, 2026-12-04) |
| EOSAT-1 orbit-average generation, NOMINAL nadir, SADA tracking, EOL, beta -30.66 deg, f 0.3576 | 45.669 W | 45.6691 W | ±0.005 W | pass | consistency with books/S3-spacecraft-power-systems NUMBERS.md H3.2 (45.7 W; closed form 45.669 W) (consistency, 2026-12-04) |
| EOSAT-1 plane-of-array constant K at BOL (eps.yaml loss stack, MPPT 0.97) | 291.2 W/m2 | 291.209 W/m2 | ±0.05 W/m2 | pass | consistency with books/S3-spacecraft-power-systems NUMBERS.md H2.1 (291.2 W/m2) (consistency, 2026-12-04) |
| EOSAT-1 K at 3-yr EOL, linear ageing 1 - 0.0275 x 3 | 267.2 W/m2 | 267.185 W/m2 | ±0.05 W/m2 | pass | consistency with books/S3-spacecraft-power-systems NUMBERS.md H2.3 (267.2 W/m2) (consistency, 2026-12-04) |
| EOSAT-1 OCV after the longest eclipse from 90 % SoC, 22.9 W for 34.94 min, 100 Wh, 24.0-33.6 V | 31.36 | 31.3597 | ±0.005 | pass | consistency with books/S3-spacecraft-power-systems NUMBERS.md H5.6 (31.4 V; script 31.360 V) (consistency, 2026-12-04) |
| EOSAT-1 peak instantaneous generation, BOL, beta 0 (wings + zenith + side panel) | 88.13 W | 88.1321 W | ±0.005 W | pass | consistency with books/S3-spacecraft-power-systems NUMBERS.md ch. 2 (P_peak_BOL_beta0 88.13 W at 73.3 deg from noon; manual about 89 W) (consistency, 2026-12-04) |
| NMC cycles to 80 % at 20 % DoD (40-60 % SOC window), fit vs measured | 10750 | 12736.6 | ±25 % | pass | Preger, Y. et al., Degradation of Commercial Lithium-Ion Cells as a Function of Chemistry and Cycling Conditions, J. Electrochem. Soc. 167, 120532, 2020, doi:10.1149/1945-7111/abae37, as tabulated in D1 §9.3.2 (10 750 cycles) (C, 2026-12-04) <https://doi.org/10.1149/1945-7111/abae37> |
| EOSAT-1 wing 3-yr Pmax fluence, 513 km, 82.6 deg equivalent, 100 um CMG front, 1.6 mm FR-4 rear, AE8 MAX + AP8 MAX | 1.6117e+12 | 1.61168e+12 | ±0.1 % | pass | consistency with books/S3-spacecraft-power-systems NUMBERS.md ch. 4 (phi3yr_WING_e_max_pmax 1.61e12 e/cm2) from the Anspaugh (1996) tables (consistency, 2026-12-04) |
| EOSAT-1 tracked-wing area for 26.5 W imaging load, EOL, worst beta, eta_ecl 0.94 | 0.1143 m2 | 0.114273 m2 | ±5e-05 m2 | pass | consistency with books/S3-spacecraft-power-systems NUMBERS.md N5.22 (0.1143 m2) (consistency, 2026-12-04) |
| EOSAT-1 EOL generation at the simulator's worst beta (-31.2 deg), cylindrical shadow, vs sim/tools/power_budget.py | 45.1 W | 45.5301 W | ±2 % | pass | consistency with sim/tools/power_budget.py (45.1 W EOL at beta -31.2 deg), recorded in sim/configs/eosat1/subsystems/eps.yaml and books/S3 NUMBERS H3.2; TOOL_MAP T7 tolerance 2 % (consistency, 2026-12-04) |

## 2. Method status

A method with at least one passing benchmark is "benchmarked"; any other is labelled
"engineering estimate" in every output that uses it, and its NUMBERS rows are of kind `estimated`.

| Method | Description | Benchmarks | Status |
|---|---|---|---|
| `k_stack` | plane-of-array constant K from the loss stack, linear or compounded ageing | eosat1-k-bol-291p2, eosat1-k-eol-267p2, d1-eosat3u-area-0p0704 | benchmarked |
| `orbit_average` | orbit-average generation by face, nadir attitude, tracked or fixed wings | eosat1-gen-eol-worst-beta-45p7, eosat1-gen-bol-max-eclipse-52p0, sim-power-budget-gen-eol-45p1 | benchmarked |
| `peak` | peak instantaneous generation | eosat1-peak-bol-beta0-88p1 | benchmarked |
| `tumbling` | tumbling convex body, Cauchy mean projected area | cauchy-cube-quarter | benchmarked |
| `array_sizing` | D1 array sizing chain (EOL, BOL, area) | d1-eosat3u-p-eol-18p49, d1-eosat3u-p-bol-21p45, d1-eosat3u-area-0p0704 | benchmarked |
| `wing_sizing` | tracked-wing area for an orbit-average load | s3-we52-wing-area-0p1143 | benchmarked |
| `battery_sizing` | battery energy P_e T_e / (DoD eta n) | d1-eosat3u-battery-11p3 | benchmarked |
| `cycle_life` | cycle life power law N = A DoD^-k (Preger 2020 via D1) | d1-nmc-30pct-5900, preger-nmc-20pct-measured | benchmarked |
| `soc_stepping` | time-stepped SoC: linear OCV, R, coulombic efficiency, CV taper | eosat1-ocv-eclipse-end-31p36 | benchmarked |
| `fluence_tables` | equivalent 1 MeV fluence from the JPL tables (interpolation) | anspaugh-p98-interp-1p34e16, s3-ch04-phi3yr-wing-1p61e12 | benchmarked |
| `remaining_factor` | remaining factor from the JPL fits | - | engineering estimate |

## 3. Independent-route checks (tests)

| # | Quantity | Check | Result | Test |
|---|---|---|---|---|
| 1 | Orbit-average generation, every face, both beta signs, f from 0 to 0.45 | closed form vs 2 000 000-point midpoint quadrature, 12 random geometries | rel. 5e-6 | `test_array.py::test_closed_form_matches_quadrature` |
| 2 | Generation profile over one orbit | mean of the 1 s profile = closed-form average; sunlit mean = sunlit average | rel. 2e-4 | `test_array.py::test_profile_mean_and_sunlit_average` |
| 3 | Fixed (stuck) wings | wing at 90 deg equals +Z area, at 0 deg equals +X area | abs. 1e-5 W | `test_array.py::test_fixed_wing_limiting_cases` |
| 4 | Peak generation | golden section vs 400 001-point grid; closed form K (A_w + hypot(A_z, A_x)) at beta 0 (S3 ch. 2) | rel. 1e-9 | `test_array.py::test_peak_against_dense_grid` |
| 5 | Tumbling body | Cauchy S/4 on a Fibonacci sphere of 200 000 directions | rel. 1e-6 | `test_array.py::test_cauchy_quarter_for_any_convex_box` |
| 6 | Wing area for a load | inverse of the forward generation; S3 sunlit route = forward route | rel. 1e-12 | `test_array.py::test_wing_area_for_is_the_inverse`, `test_sizing_battery.py::test_wing_sizing_forward_route` |
| 7 | D1 chain | hand product of D1 Steps 2 to 4 | rel. 1e-14 | `test_sizing_battery.py::test_d1_chain_by_hand` |
| 8 | Cycle life | `dod_allowed` is the inverse of `cycle_life` for NMC, NCA, LFP | rel. 1e-12 | `test_sizing_battery.py::test_battery_energy_and_cycle_life` |
| 9 | SoC, constant discharge | SoC drop = P t / E; V = OCV + I R | abs. 1e-12 | `test_sizing_battery.py::test_constant_discharge_closed_form` |
| 10 | SoC, CV taper | exponential closed form 1 - SoC = 0.1 exp(-t/tau) | abs. 2e-5 | `test_sizing_battery.py::test_cv_taper_exponential_closed_form` |
| 11 | Periodic orbit | no net stored energy per orbit; swing = eclipse energy / E | abs. 1 J; rel. 1e-9 | `test_sizing_battery.py::test_charge_efficiency_and_periodic_energy_balance` |
| 12 | SoC against the simulator | the simulator's logged generation minus load, fed to the tool, reproduces the simulator's SoC trace (S3 WE13.2 runs, nominal and worst profiles, 2 267 and 9 070 steps of 10 s) | 1e-9 points; voltage RMS 0.020 V (simulator noise 0.02 V) | `test_eosat1_s3.py::test_soc_replica_of_simulator_trace` |
| 13 | Simulator as an external program | `sim/tools/power_budget.py` run as a separate process (no import): EOL generation and closure ratio within 2 % at both sizing betas; beta over the year within 0.05 deg with the SGP4 node rate | +1.0 % and +1.5 %; 0.020 deg | `test_eosat1_s3.py::test_crosscheck_runs_simulator_as_external_program` |
| 14 | Fluence tables | grid nodes returned exactly; retrograde i = prograde 180 - i; log midpoint = geometric mean | rel. 1e-12 | `test_radiation.py` |
| 15 | Remaining factor | inverse by bisection; floor below 1e13 | abs. 1e-9 | `test_radiation.py::test_remaining_factor_fits_and_inverse` |
| 16 | Data integrity | SHA-256 of every shipped table against `data/MANIFEST.yaml`; a changed table is refused | exact | `test_radiation.py::test_manifest_checksums`, `test_checksum_refuses_a_changed_table` |
| 17 | SpaceCDF Phase A limiting case | `spacecdf_common.physics.power.compute_power_budget` with no payload and no heater: battery energy, cycle count and array area equal the tool's (TOOL_MAP section 0 rule) | rel. 1e-12 | `test_powerbal_cases_cli.py::test_spacecdf_phase_a_limiting_case` |

## 4. EOSAT-1 numbers the tool reproduces

Each row is asserted by `tests/test_eosat1_s3.py` against the S3 scripts' recorded outputs
(`books/S3-spacecraft-power-systems/analysis/out/*.json`, read only) and by the example cases in
`examples/eosat1/` (`expect:` blocks, run by `test_powerbal_cases_cli.py::test_examples_reproduce_their_sources`).

| S3 number | Quantity | Volume | Tool | Tolerance in the test |
|---|---|---|---|---|
| H1.1 | orbit period | 94.49 min | 94.488 min | rel. 1e-12 |
| H1.4 | abs(beta) range over a year (J2 node rate) | 20.62-30.66 deg | 20.622-30.660 deg | 0.005 deg |
| H1.6 | eclipse fraction range (cylindrical) | 0.3576-0.3698 | 0.35756-0.36981 | 2e-6 |
| H2.1 / H2.3 | K at BOL / 3-yr EOL | 291.2 / 267.2 W/m2 | 291.209 / 267.185 W/m2 | rel. 1e-12 |
| H3.1-H3.4 | orbit-average generation BOL/EOL at worst beta and longest eclipse | 49.8 / 45.7 / 52.0 / 47.7 W | 49.776 / 45.669 / 51.998 / 47.709 W | rel. 2e-5 |
| H3.5 | wing pair at normal incidence, BOL | 69.9 W | 69.890 W | rel. 1e-12 |
| ch. 2 | peak generation BOL, beta 0; tumbling body BOL | 88.13 W; 9.261 W | 88.132 W; 9.2607 W | rel. 1e-6, 2e-5 |
| H5.1 / H5.2 | eclipse energy / nameplate DoD, longest eclipse | 13.34 Wh / 13.34 % | 13.336 Wh / 13.336 % | rel. 5e-6 |
| H5.4 / H5.5 | cycles per year / NMC cycle life at that DoD | 5566 / 27 285 | 5566.4 / 27 285 | rel. 2e-5 |
| H5.6 | OCV at the end of the longest eclipse from 90 % | 31.36 V | 31.360 V | 2e-4 V |
| H6.1 / H6.2 / H6.3 | energy margin per orbit EOL / GSFC margin | 35.86 / 39.07 Wh / 49.9 % | 35.857 / 39.068 Wh / 49.86 % | rel. 2e-5 |
| N5.22-N5.24 | tracked-wing area for 22.9 and 26.5 W | 0.0893 / 0.1143 / 0.0860 / 0.1094 m2 | same to 4 digits | rel. 2e-5 |
| N5.27 | largest load the 0.240 m2 wings carry | 44.65 / 46.61 W | 44.65 / 46.61 W | rel. 1e-5 |
| WE7.1 | battery energy cases A, B (20 % fade), C | 38.1 / 96.27 / 32.45 Wh | 38.10 / 96.27 / 32.45 Wh | rel. 1e-5 |
| ch. 4 | 3-yr fluence, wing and body, Pmax/Voc/Isc, AE8 MAX/MIN | 1.6117e12 (wing Pmax) | identical (12 cases) | rel. 1e-9 |
| ch. 4 | remaining factor Pmax ASEC (floored) / Spectrolab | 0.98731 / 0.99614 | identical | rel. 1e-12 |

## 5. Disagreements found and what is open

* **`eps.yaml` K comment.** The comment in `sim/configs/eosat1/subsystems/eps.yaml` gives
  K = 292 W/m2 BOL and 267.9 W/m2 at EOL; the stack it lists gives 291.2 and 267.2 W/m2. S3 H2.1
  calls 292 a rounding, but 291.2 rounds to 291; the comment is 0.27 % high (as if S were about
  1364.7 W/m2). The tool and S3 agree; the comment is the outlier. No conclusion depends on it.
* **The 1.57x closure ratio.** TOOL_MAP T7 and the `eps.yaml` comment quote 45.1 W against a
  "28.8 W nominal load" (1.57x). `power_budget.py` today reports a nominal load of 22.7-22.9 W and
  a ratio of 1.97-1.99 at the worst beta; 28.8 W is the stale manual figure (S3 H4.3 notes the
  manual's ~29 W as stale). The tool reproduces the simulator's current ratio within 1.1 %
  (`c2o-powerbal crosscheck`); 45.1/28.8 = 1.566 is reproduced only as arithmetic.
* **Generation offset to the simulator.** The tool is +1.0 % (worst beta) and +1.5 % (longest
  eclipse) above `power_budget.py`, inside the 2 % tolerance; S3 ch. 13 attributes the offset to
  the simulator parking the drive through eclipse (finding S3-DR-23).
* **S3 App. C Array 3 (beta fails after day 330).** With the SGP4 secular node rate of the TLE
  (`orbit: {node_rate: sgp4}`) the tool's beta stays within 0.020 deg of the simulator over the
  whole year (0.546 deg with S3's J2 rate). The range becomes 20.76-31.18 deg, matching the
  simulator's 20.8-31.2 deg. S3's own numbers use J2, so the EOSAT-1 examples keep J2.
* **Not benchmarked:** the remaining-factor fits (no published worked value found; outputs are
  labelled engineering estimate). Tada et al. (1982) is the method reference (record confirmed)
  but no numeric case from it is reproduced. ECSS-E-ST-20-08C and ECSS-E-HB-20-02A (TOOL_MAP)
  were not used: neither gives a worked number for these methods. Preger et al. (2020) could not
  be fetched (DOI page refused the automated client); its values are taken as tabulated in D1.

## 6. Sources checked

| Source | Identifier | Check on 2026-12-04 |
|---|---|---|
| Anspaugh, B. E., *GaAs Solar Cell Radiation Handbook*, JPL Publication 96-9 (NASA-CR-203421), 1 July 1996 | https://ntrs.nasa.gov/citations/19970010878 | NTRS record: title, author, report numbers, date, PDF available. Table values as transcribed by S3 ch. 4 on 2026-12-01. |
| Tada, H. Y., Carter, J. R., Anspaugh, B. E., Downing, R. G., *Solar Cell Radiation Handbook*, JPL Publication 82-69 (NASA-CR-169662), 1 Nov 1982 | https://ntrs.nasa.gov/citations/19830006416 | NTRS record confirmed (method reference only) |
| Preger, Y. et al., J. Electrochem. Soc. 167, 120532, 2020 | https://doi.org/10.1149/1945-7111/abae37 | not confirmed: fetch refused |
| Newland, F., *Concurrent Spacecraft Design* (D1), ch. 9 | `books/D1-concurrent-spacecraft-design/chapters/09_power_and_thermal.md` | read in this checkout |
| S3 *Spacecraft Power Systems* NUMBERS.md and analysis outputs | `books/S3-spacecraft-power-systems/` | read in this checkout |

# Appendix C — Tool Validation Cases

An analysis is evidence only if the software that produced it has been shown to give correct answers to problems with known solutions. This appendix lists the validation cases behind the volume's numbers. The C2O tool map assigns three environment tools to D3: `radenv` (trapped and solar spectra, dose–depth, SEE rates, displacement damage), `orbenv` (density, atomic oxygen, drag lifetime) and `mmod` (meteoroid and debris flux, impact risk) [TOOLS.md, `tools/TOOL_MAP.md`], plus the geomagnetic functions of TOOLS.md §2.4. None of them was built when the chapters were drafted; all three now exist in `tools/`, each with a `VALIDATION.md` that records the cases it reproduces. The chapters' scripts were their prototypes and still produce the book's numbers, and the cases below are the benchmarks set for each tool. Every case is run by the script named; "open" marks a benchmark defined here but not yet run, because it needs a registered web service or a licensed model that the drafting environment could not reach.

The tolerance is the agreement the case demands; the result is what the script achieved in this edition.

## C.1 Geomagnetic field and coordinates (`radenv` and the TOOLS.md §2.4 functions)

**Table C.1** — Validation of the geomagnetic field and coordinate calculations.

| Case | What is reproduced | Source of truth | Tolerance | Result | Script |
|---|---|---|---|---|---|
| G1 | IGRF-14 synthesis at four points (Ottawa surface, SAA, Svalbard, equator at 506 km) | `ppigrf` 2.1, independent code with the NOAA coefficients | 1 nT | 0.11 nT max | `ch13_igrf_vs_dipole.py` |
| G2 | $\mathbf B = -\nabla V$ | Central differences of the scalar potential | 10⁻³ nT | < 10⁻⁶ nT | same |
| G3 | $\nabla\cdot\mathbf B = 0$ | Physical law | 10⁻⁶ of $\lvert B\rvert/r$ | 10⁻¹⁰ | same |
| G4 | Degree-1 field at pole and equator | Closed-form centred dipole; ratio 2 | exact to print precision | 47 240.7 / 23 620.3 nT | same; `ch02_igrf_track.py` |
| G5 | IRBEM field against `ppigrf` along the track | Independent implementations | 100 nT RMS (IRBEM's IGRF table ends at 2025) | 54 nT RMS | `ch02_igrf_track.py` |
| G6 | McIlwain L of ground stations | Field-line tracing to the apex | 0.1 $R_E$ | within 0.1 | `ch02_igrf_track.py` |
| G7 | Størmer constant | $\mu_0Mc/(16\pi a^2)$ computed separately | 0.1 % | identical (14.19 GV) | `ch04_cutoff_transmission.py`, `ch91_constants.py` |
| G8 | WMM2025 test values | WMM2025 technical report | 1 nT | open | — |

## C.2 Radiation environment and effects (`radenv`)

**Table C.2** — Validation of the radiation calculations.

| Case | What is reproduced | Source of truth | Tolerance | Result | Script |
|---|---|---|---|---|---|
| R1 | Trapped fluxes along the orbit, AP-8 MIN / AE-8 MAX | Two independent runs (Chapter 3 and Chapter 9 wrappers) | 1 % | AE-8 MAX > 1.5 MeV 1 067 vs 1 068 cm⁻² s⁻¹ | `ch03_trapped_spectra.py`, `ch09_charging.py` |
| R2 | Same, against SPENVIS for the EOSAT-1 TLE | SPENVIS run (input deck to be committed) | 10 % (> 10 MeV p, > 1 MeV e⁻) | open | — |
| R3 | ESP solar-proton fluences | ECSS-E-ST-10-04 Table I-4 (8 entries) | 1 % | 0.30 % max | `ch04_cutoff_transmission.py` |
| R4 | GCR local interstellar spectrum normalisation | Published figure of the BON2020 model; independent proton LIS | 10 % | within 8 % above 1 GeV (after the normalisation recorded in CHANGES_ch07) | `ch07_see_rate.py` |
| R5 | CSDA ranges and stopping powers | NIST PSTAR/ESTAR/ASTAR tables | table reproduction exact; Bethe within a few % above 10 MeV | as required | `ch05_range_energy.py` |
| R6 | LET-to-charge conversion | 22.5 MeV/pC (ECSS-E-HB-10-12) | 0.5 % | 22.47 MeV/pC | `ch05_range_energy.py` |
| R7 | Solid-sphere dose–depth at 1, 2.5, 5, 10 mm Al | SHIELDOSE-2 in SPENVIS or OMERE for the same orbit | 25 % | open | — |
| R8 | Sector dose | Solid sphere at uniform thickness (limiting case); 1 800-ray rerun | sector ≤ sphere at minimum wall; 1 % between ray sets | 2 907 ≤ 10 613 rad; 2 914 rad with 1 800 rays | `ch06_sector.py` |
| R9 | Proton dose at 2.5 mm | Penetrating fluence × mean stopping power (hand route) | 10 % | 296 vs 284 rad | `ch06_dose_depth.py` |
| R10 | SEE rate, step cross-section | Closed form | 0.1 % | exact | `ch07_see_rate.py` |
| R11 | Chord distribution of a thin plate | Monte Carlo of isotropic tracks | 1 % | 0.1251 vs 0.125 | same |
| R12 | Weibull fit | Recovery of known parameters from synthetic data | within imposed scatter | recovered | same |
| R13 | SEE rate for a stated Weibull device | CRÈME96 or OMERE for the same device and orbit | 20 % | open | — |
| R14 | EDAC uncorrectable words | Monte Carlo of upsets into words | statistical | 0.4595 vs 0.4522 (2 yr, no scrub) | `ch07_edac_scrub.py` |
| R15 | Solar-cell remaining factor | OMERE solar-cell module, same inputs | 2 % in remaining factor | open | — |
| R16 | NIEL tables | ECSS-E-HB-10-12 Tables 8–10 (one misprint corrected, CHANGES_ch08) | table reproduction | as required | `ch08_ddd_solar.py` |

## C.3 Neutral atmosphere, drag and atomic oxygen (`orbenv`)

**Table C.3** — Validation of the atmosphere, lifetime and atomic-oxygen calculations.

| Case | What is reproduced | Source of truth | Tolerance | Result | Script |
|---|---|---|---|---|---|
| A1 | Natural lifetime by the configuration's method | `prop.yaml`: 5.0 yr (CIRA-72 mean) | 2 % | 4.955 yr | `ch14_lifetime.py` |
| A2 | Disposal-orbit lifetime by the configuration's method | `prop.yaml`: 1.5 / 4.2 yr | 5 % | 1.46 / 4.17 yr | `ch14_disposal.py` |
| A3 | Eccentric integrator at $e$ = 0 | Circular integrator | 0.5 % | 4.951 vs 4.955 yr | `ch14_disposal.py` |
| A4 | Closed-form lifetime | D1 exponential-atmosphere formula | sign and size of the expected bias | +6.7 % (closed form long, as expected) | `ch14_lifetime.py` |
| A5 | Global-mean density at 513 km, F10.7 = 140 | NUMBERS.md H3 baseline | exact | equal | `ch10_ao_fluence.py`, `ch14_lifetime.py` |
| A6 | NRLMSIS 2.1 against NRLMSISE-00 | Second model | report spread | 0.894 ratio | `ch14_lifetime.py` |
| A7 | Along-track error from unmodelled drag | Numerical double integration | 0.1 % | agree to the metre | `ch14_storm_drag.py` |
| A8 | Drifting-Maxwellian AO flux | Monte Carlo; cold-beam limit | 0.1 % | ≤ 0.06 %; 0.11 % | `ch10_ao_fluence.py` |
| A9 | Two-year ram AO fluence | NUMBERS.md H4 baseline | 1 % | 7.74 vs 7.75 × 10²⁰ | `ch10_ao_fluence.py` |
| A10 | Lifetime hindcast of a decayed object | Archived TLEs and observed indices | 15 % | open | — |
| A11 | Lifetime against ESA DRAMA/OSCAR for EOSAT-1 | DRAMA run | 15 % | open | — |

## C.4 Plasma, thermal and contamination

**Table C.4** — Validation of the Part III calculations.

| Case | What is reproduced | Source of truth | Tolerance | Result | Script |
|---|---|---|---|---|---|
| P1 | Debye length | NASA-HDBK-4006A form | 0.1 % | 0.05 % | `ch09_charging.py` |
| P2 | Floating potential | Closed form vs numerical root; stationary-sphere limit | 0.1 % | equal; −1.03 V both routes | same |
| P3 | Array floating fraction | NASA-HDBK-4006A 90 % rule | 2 % | 0.907 vs 0.90 | same |
| T1 | Plate view factor to Earth | Numerical integration; the simulator's own function in a subprocess | 10⁻⁵ | 5.6 × 10⁻⁶; identical | `ch12_thermal_env.py` |
| T2 | Eclipse fraction and β range | O1 number log; cylindrical vs conical shadow | 0.1° in β; 0.5 % in fraction | 0.1°; 0.370 vs 0.371 | same |
| C1 | Contamination deposit | Closed form without re-evaporation | 0.1 % | 2.349 vs 2.348 µg/cm² | `ch11_contamination.py` |

## C.5 Meteoroids and debris (`mmod`)

**Table C.5** — Validation of the MMOD calculations.

| Case | What is reproduced | Source of truth | Tolerance | Result | Script |
|---|---|---|---|---|---|
| M1 | Earth-shielding factor | Sphere average equals $\tfrac12(1+\cos\eta)$ | 10⁻⁵ | 0.669132 vs 0.669132 | `ch15_mmod.py` |
| M2 | Ballistic limit implementation | NASA JSC-64399 Figure 4-2: perforation at $t/d$ = 3, glass on Al, 5.9 km/s | 10 % | $t/d$ = 3.2 | same |
| M3 | Debris flux order of magnitude | ESA-SER2025 count (> 1 cm) in a uniform shell | factor 3 | factor 1.74 | same |
| M4 | ORDEM 3.x sample case | ORDEM user-guide sample (usage agreement) | as published | open | — |
| M5 | MASTER-8 sample run | ESA SDUP | as published | open | — |

## C.6 Simulator cross-checks

**Table C.6** — Cross-checks against the EOSAT-1 configuration and simulator.

| Case | What is compared | Result | Chapter |
|---|---|---|---|
| S1 | Residual-dipole torque against the `aocs.yaml` comment (≈ 5 × 10⁻⁷ N·m) | 5.2 × 10⁻⁷ N·m maximum | 13 |
| S2 | Magnetorquer torque at 30 µT against `aocs.yaml` | 4.8 × 10⁻⁵ N·m, identical | 13 |
| S3 | Simulator dipole range against NUMBERS.md H2 | 24.90–50.06 µT, identical | 2, 13 |
| S4 | Drag make-up recomputed from `prop.yaml` design density | 7.56 m/s per year, 15.1 m/s over two years | 14 |
| S5 | Single-node body temperatures against the simulator's network | 2–16 K below the network, expected direction | 12 |
| S6 | Upset rate against the simulator constant | 5.2–10.7 per day against 12.96 per day | 7, 16 |

## C.7 What remains open

Nine benchmarks are defined but not run: SPENVIS trapped fluxes (R2) and SHIELDOSE-2 dose–depth (R7), a CRÈME96 or OMERE SEE rate (R13), the OMERE solar-cell factor (R15), the WMM2025 test values (G8), a decay hindcast (A10), a DRAMA lifetime (A11) and the ORDEM and MASTER sample cases (M4, M5). Each needs either a registered web service or a model distributed under agreement. They are the first tasks for the tools `radenv`, `orbenv` and `mmod` when they are built, and the volume's numbers that depend on them carry the internal checks above until then.

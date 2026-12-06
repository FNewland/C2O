# Appendix C — Tool Reference and Validation Cases

This appendix describes the software capabilities the book's analyses need, says where each one lives or will live in C2O, lists the open benchmarks each must reproduce before its results can close a verification item, and records what the volume's analysis scripts already achieve against those benchmarks. No C2O tool for L2 is built at this edition; the scripts in `analysis/` carry the implementations, and their validation results below are the starting point for the tools.

## C.1 Where the capabilities live

The volume's plan proposed five capabilities (TOOLS.md, T1 to T5). The series tool map, written at the same time, allocates the underlying physics to the volumes that own it and gives L2 one package of its own, a compliance tool that assembles a debris-mitigation report from the others (`tools/TOOL_MAP.md`, T20). Table C.1 maps one to the other.

**Table C.1** — L2's capabilities, the tool-map packages that will provide them, and the scripts that stand in for them in this edition.

| Capability (TOOLS.md) | Tool-map package (owner) | Stand-in scripts in this edition | Chapters |
|---|---|---|---|
| T1 Lifetime and disposal compliance | `orbenv` lifetime (D3), `dvbud` deorbit sizing (S5), `compliance` verdict (L2) | `00_baseline_check.py`, `ch03_lifetime.py`, `ch05_lifetime_compliance.py`, `ch06_disposal_trade.py` | 3, 5, 6, 10, 15 |
| T2 Demise screening and casualty area | `compliance` over SpaceCDF's re-entry casualty model (L2) | `ch08_demise_screen.py` | 8 |
| T3 Footprint, index and rating self-assessment | `compliance` (L2), with `mmod` flux (D3) | `ch10_footprint.py`, `ch14_ssr_self_assessment.py` | 10, 14, 15 |
| T4 Brightness | not in the tool map; proposed for `compliance` (L2) | `ch11_brightness.py` | 11 |
| T5 Screening life-cycle assessment | not in the tool map; proposed for `compliance` (L2) | `ch12_lca_screen.py` | 12 |

*[Sources: TOOLS.md; `tools/TOOL_MAP.md` §3 (T9, T11, T12, T20)]*

Every script reads EOSAT-1's configuration through the same loader as `00_baseline_check.py`, so a change to the configuration moves every number together. The rule of the tool map applies to the scripts as it will to the tools: a method without a passing benchmark is labelled an engineering estimate and may not close a verification item on its own.

## C.2 Lifetime and disposal compliance (T1)

**Inputs.** Orbit (circular altitude, or apogee and perigee), mass, drag coefficient and area or ballistic coefficient, an atmosphere (the CIRA-72 exponential table with the configuration's activity scalings, or NRLMSIS 2.1 through pymsis), a solar-activity scenario or an ensemble, a rule (5 or 25 years, and the percentile to compare), and optionally a disposal target.

**Method.** Circular decay $\dot a = -\rho\sqrt{\mu a}/B$ integrated to 120 km; for an eccentric orbit, the orbit-averaged Gauss equations for $a$ and $e$ under tangential drag; ensembles over activity scenarios and ballistic-coefficient multipliers; the inverse problem (perigee for a target lifetime) by bisection.

**Benchmarks and results.** Table C.2.

**Table C.2** — Lifetime validation cases.

| Case | Benchmark | Result in this edition | Status |
|---|---|---|---|
| V1 Closed form | For an exponential atmosphere with constant scale height, $t = HB/(\rho_0\sqrt{\mu a_0})\,(1-e^{-\Delta h/H})$; tolerance 0.5 % | 513 → 450 km: 3.3183 against 3.3247 yr (−0.19 %); 513 → 300 km: 5.1015 against 5.1224 yr (−0.41 %); 400 → 300 km: 0.6110 against 0.6126 yr (−0.27 %) | Pass |
| V2 EOSAT-1 regression | 4.95 / 14.15 yr natural, 1.46 / 4.17 yr disposal (NUMBERS.md H1, H3) | Reproduced exactly; ratio of solar-minimum to mean lifetime 2.857 = 1/0.35 | Pass |
| V2b Second method | Trapezoid quadrature of $\int B/(\rho\sqrt{\mu a})\,da$; eccentric solver at $e = 0$ | 4.95 and 14.15 yr by quadrature; 4.95 yr from the eccentric solver | Pass |
| V2c Brackets | Eccentric disposal orbit between circular orbits at its perigee and at its mean altitude | 0.54 < 1.46 < 1.71 yr (mean activity) | Pass |
| V3 NRLMSIS cross-check of the configuration | prop.yaml's 4.7 yr (F10.7 140), 33 yr (sustained 70), 7.2 yr (disposal orbit, sustained 70) | 5.45, 29.24 and 6.59 yr with global-mean NRLMSIS 2.1 (Chapter 3); 5.45, 29.23 and 6.58 yr (Chapter 5); S5 obtains 5.45, 29.2 and 6.59 yr | Not reproduced; three independent scripts agree with each other, so the configuration's averaging, Ap or stop altitude should be stated |
| V4 Observed decay of a real CubeSat | Fitted B and predicted re-entry date against public element sets | Not run; object to be chosen with O3 | Pending |
| V5 Cross-tool | Same inputs through Orrery's drag module | Orrery not available on this machine | Pending |

*[Source: `analysis/appC_validation.py` (V1, V2); `analysis/00_baseline_check.py` (V2b, V2c); Chapters 3 and 5; S5 Appendix F]*

Until V4 passes, the lifetime results of this book are analyses with independent internal checks but no comparison with an observed decay. Chapter 3's ensemble, which uses NOAA's cycle-25 prediction and cycle-26 scenarios from SpaceCDF's disposal model, adds the solar-cycle dependence that the configuration's single scalings leave out.

## C.3 Demise screening and casualty area (T2)

**Inputs.** Component list (shape, dimensions, mass, material from an open property table, number), break-up altitude (78 km, ESSBHBU003), entry state, inclination and the population density under the ground track.

**Method.** Lumped-mass heating along a ballistic trajectory from break-up, demise when the absorbed heat exceeds the heat to melt; for survivors, impact energy against 15 J, casualty area $A_c = \sum(0.6 + \sqrt{A_i})^2$ with the 0.36 m² human cross-section (ESSBSTU004), and casualty expectation from the population density under the ground track.

**Benchmarks and results.**

**Table C.3** — Demise validation cases.

| Case | Benchmark | Result in this edition | Status |
|---|---|---|---|
| D1 Handbook thresholds | ESSBHBU003: steel flywheels above about 1 kg and similar dense parts may survive; aluminium parts demise | Steel flywheel series: 0.1, 0.25 and 0.5 kg demise; 1.0, 1.5, 2.0 and 3.0 kg survive (demise ratio 1.0 to 0.78) | Consistent with the handbook's threshold |
| D2 EOSAT-1 screen | All parts demise at nominal heating | No survivor at nominal heating; with heating × 0.6 the four flywheels survive with 43.7 J each, casualty expectation 2.66 × 10⁻⁵ | Engineering estimate (masses and materials assumed, X-3 to X-5) |
| D3 Material trade | Titanium tank against aluminium (former module's tank) | Aluminium demises at 74.2 km; a titanium tank survives (demise ratio 0.72, 20.6 J), casualty area 0.477 m², expectation 7.67 × 10⁻⁶ | Engineering estimate |
| D4 Comparison with DRAMA/SARA or DAS | A published open comparison case | Not found (SOURCES.md, still to verify) | Pending |

*[Source: `analysis/ch08_demise_screen.py` (output `ch08_demise_screen.out.json`); `analysis/appC_validation.py`]*

The screen is labelled a screening tool until D4 passes. Chapter 8 explains why a real project runs ESA's or NASA's tools before its critical design review.

## C.4 Footprint, environmental index and rating (T3)

**Inputs.** Mission profile (orbit, area, active phase, disposal plan and its probability), shell density or flux, and, for the rating, the answers to the SSR framework's questions with the evidence level of each.

**Method.** Area-time product and expected impacts; an environmental index that weights each year in orbit by the residence time of fragments at that altitude, relative to a reference mission (Chapter 10); the SSR framework's Mission Index formulae, module weights and verifiability factors (Chapter 14).

**Table C.4** — Footprint and rating validation cases.

| Case | Benchmark | Result in this edition | Status |
|---|---|---|---|
| F1 Area-time products | Hand calculation, $A(t_{act} + L)$ | 0.4865, 0.2422, 1.1305 and 0.4319 m²·yr, matching 0.487, 0.242, 1.130 and 0.432 (H6) | Pass |
| F2 Index limiting case | With every fragment lifetime equal, the index reduces to the area-time product | 1.487 m²·yr for the tumbling area, equal to the natural-decay area-time product (Chapter 10) | Pass |
| F3 SSR constants | Weights 50/15/15/15/5 summing to 1; factors 0.5/0.6/0.8/1.0 | Sum 1.0; factors as published | Pass |
| F4 SSR total by hand | Weighted sum written out term by term | 0.362, equal to the module loop | Pass |
| F5 Second route to the relative index | Chapter 10's fragmentation-weighted index against the area-time proxy | 0.551 against 0.538; $S_r$ differs by 0.012 | Consistent |
| F6 Expected impacts against Orrery's shell model | Same orbit through Orrery | Orrery not available | Pending |

*[Source: `analysis/appC_validation.py`; `analysis/ch10_footprint.py`; `analysis/ch14_ssr_self_assessment.py`]*

The index of Chapter 10 is not ESA's health index and says so; the rating score of Chapter 14 is not a rating.

## C.5 Brightness (T4)

**Inputs.** Facet model (areas and normals from geometry.yaml, diffuse reflectance from tcs.yaml absorptivities, a specular fraction, X-8), attitude law, orbit and observer site.

**Method.** Sum of Lambertian and Phong facet terms with phase angle and range; magnitude relative to the Sun's −26.76 Vmag; time series over a year of passes from six reference observatories.

**Table C.5** — Brightness validation cases.

| Case | Benchmark | Result in this edition | Status |
|---|---|---|---|
| B1 Flat plate | Closed-form phase function of a Lambertian plate | 0.07958 by both routes | Pass |
| B2 Lambertian sphere | Closed-form phase function at 60° against Monte Carlo over facets | 0.03877 (closed form) against 0.0387 (Monte Carlo) | Pass |
| B3 Measured brightness of a satellite of known geometry | Open photometric dataset | Not chosen | Pending |

*[Source: `analysis/ch11_brightness.py` (checks block of `ch11_brightness.out.json`)]*

## C.6 Screening life-cycle assessment (T5)

**Inputs.** Launch vehicle and its propellant masses, the allocation rule (X-9), emission indices, ground-segment energy and grid factors, re-entry ablation assumptions.

**Method.** The four phases of the ESA handbook; launch share by mass, by payload count and by volume; emissions from primary emission indices; re-entry alumina and nitric oxide from ablation fractions; ranges instead of point values.

**Table C.6** — Life-cycle screening validation cases.

| Case | Benchmark | Result in this edition | Status |
|---|---|---|---|
| L1 Emission arithmetic | Primary emission index of kerosene for CO₂ expressed per tonne of propellant | 637 kg of CO₂ per tonne, the index used for every launch share | Pass |
| L2 Re-entry aluminium | Ablated mass × aluminium fraction | 3.84 kg of aluminium in the ablated mass | Pass |
| L3 Ground-segment passes | 103 passes in 48 h (orbit.yaml comment, `pass_gap_analysis.py`) | 103 passes in 48 h from the script's own pass computation | Pass |
| L4 Per-launch emissions of one vehicle against Barker2024's dataset | Open inventory | Propellant masses and indices taken from the dataset; a full per-launch reproduction not yet run | Partial |
| L5 Mass balance | Inventory mass equals bill-of-materials mass | Manufacture not quantified in this edition | Pending |

*[Source: `analysis/ch12_lca_screen.py` (checks block of `ch12_lca_screen.out.json`); Barker2024]*

## C.7 Running the cases

From the volume folder:

```
python3 -I analysis/00_baseline_check.py        # H1-H6, S1
python3 -I analysis/appC_validation.py          # V1, V2, F1, F3 and a summary of the others
python3 -I analysis/ch08_demise_screen.py       # D1-D3
python3 -I analysis/ch11_brightness.py          # B1, B2
python3 -I analysis/ch12_lca_screen.py          # L1-L3
```

`ch03_lifetime.py` takes several minutes and needs pymsis for the NRLMSIS cases; `ch15_extend_or_dispose.py` takes about two minutes because it integrates many disposal orbits. Each script writes its results beside itself, and the figure scripts read those files, so the order above is also the order in which to rebuild the figures.

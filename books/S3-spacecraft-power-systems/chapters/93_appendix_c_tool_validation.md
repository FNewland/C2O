# Appendix C — Tool validation cases

The drafting plan of this volume proposed two engineering tools for the C2O collection, an array and energy-balance package and a battery-cycling package, each with validation benchmarks drawn from open, citable cases (TOOLS.md, §2). The series tool map has since merged them into a single planned tool, T7 `powerbal`, owned by this volume, with array sizing, energy balance, battery cycling and end-of-life functions (`tools/TOOL_MAP.md`). At the time of writing the tool is a plan; it is not yet built. This appendix records the benchmarks it must pass and, for each, what the volume's analysis scripts already show, because those scripts are the reference implementations the tool will be checked against.

A benchmark is a case with published inputs, a published or independently computed result, and a tolerance. The tool map's rule is that a method without a passing benchmark is labelled an engineering estimate and may not be used to close a verification item. The same rule is applied here to the scripts.

**Table C.1** — Validation benchmarks of the planned power tool and their status with the volume's analysis scripts (`analysis/C_validation.py`).

| Benchmark | Case and tolerance | Result in this volume | Status |
|---|---|---|---|
| Array 1 | 3G30-Adv MPP from the single-diode fit (Vmp 2.411 V, Jmp 16.71 mA/cm², Pmp 403 W/m²; 0.5 %) | Vmp 2.411 V, Jmp 16.71 mA/cm², Pmp 402.9 W/m² | pass (XTJ Prime not run) |
| Array 2 | single-diode solution against pvlib singlediode (1e-6 relative) | pvlib not installed; Lambert-W vs root finding 2.5e-13 A (A.4) | open (interim check passes) |
| Array 3 | β within 0.5° and eclipse fraction within 0.01 of power_budget.py over a year | β 0.54° (≤ 0.48° to day 330); fraction 0.0022 | fraction pass; β fails after day 330 |
| Array 4 | D1 EOSat-3U chain: 18.49 W EOL, 21.45 W BOL, 0.0704 m² | 18.48 W, 21.45 W, 0.0704 m² | pass |
| Array 5 | EOSAT-1 orbit-average generation within 2 % of power_budget.py | +1.09 to +1.67 % over 25 dates (ch13) | pass |
| Array 6 | DET bus behaviour of Rojas2020 at its published design point | not reproduced | open |
| Battery 1 | capacity fade of PCoE B0005/B0006/B0018 within data scatter | B0005 only: 101 cycles to 80 % at 100 % DoD (ch06 N6.12) | partial |
| Battery 2 | Preger2020 cycles to 80 % at 20/60/100 % DoD | D1 NMC fit / measured 1.18 / 0.59 / 1.44 (ch06 N6.26) | tolerance to be set (scatter ≈ 1.7×) |
| Battery 3 | GomSpace cell: 3500 mAh to 2.5 V and 3100 mAh to 2.95 V at 1.5 A | anchored OCV reproduces both by construction (residual < 1e-15 V, ch06) | pass by construction |
| Battery 4 | voltage response against PyBaMM SPM/DFN for a 1C pulse | not run | open |
| Battery 5 | EOSAT-1 per-orbit SoC minimum within 1 % of power_budget.py with the same R, OCV, η | replica difference 0.000 points over 3 orbits (ch13 WE13.2) | pass |

*[Source: analysis/C_validation.py; out/C_validation.md; TOOLS.md §2; tools/TOOL_MAP.md (T7); D1 ch. 9 worked example; SoA2026 Table 3-1; Preger2020; PCoE-battery]*

## C.1 Notes on the benchmarks

**Array 1, cell maximum-power point.** The single-diode fit of Chapter 3 and Chapter 5 is constructed to pass through the datasheet maximum-power point, so reproducing it tests the fit's solver and not its physics. A stronger test fits a second cell (the Spectrolab XTJ Prime of the same NASA table) and compares the fitted curve with a published I–V curve; the open table gives the four points but not the curve, so the stronger test waits for an open datasheet.

**Array 2, single-diode solution.** The benchmark names pvlib's `singlediode` function as the reference [pvlib]. pvlib was not available in the drafting environment, so the interim check is between two independent solutions in the volume's own code, the explicit Lambert-W form and bracketed root finding, which agree to 2.5 × 10⁻¹³ A (Appendix A.4). The pvlib comparison should be run when the tool is built.

**Array 3, β and eclipse fraction.** The eclipse fraction passes comfortably. The β angle fails the 0.5° tolerance after day 330 of the year, reaching 0.54° at day 360, because Chapter 2's analytic node rate (0.9872°/day, from the mean motion with the J2 term) and the simulator's SGP4 propagation drift apart; the drift is linear in time and is zero at the TLE epoch. The tool should either propagate the node with the same model as the simulator or carry the tolerance as a function of time from epoch. No conclusion of this volume depends on the last month's 0.04° excess: the β term contributes at most 0.14 W to the closed-form generation (Chapter 13, Table 13.4).

**Array 4, D1's EOSat-3U chain.** The sizing chain of D1 reproduces its worked example: 18.48 W at EOL (D1 prints 18.49 W, rounding the eclipse term to 3.49 W before adding), 21.45 W at BOL and 0.0704 m² of array. This benchmark protects the shared method between D1 and this volume.

**Array 5, EOSAT-1 generation.** The closed form is 1.09 to 1.67 % above the simulator over 25 dates of the year, inside the 2 % tolerance. Chapter 13 attributes the whole offset to the simulator's drive parking through eclipse (finding S3-DR-23); with that term removed, the agreement is −0.30 to +0.22 %, and a tolerance of 0.5 % would be appropriate once the simulator keeps the drive turning.

**Array 6, direct energy transfer.** Rojas et al. publish an open, worked design of a lean DET power system with bus-voltage regulation by a bi-directional buck converter [Rojas2020]. Chapter 8 used the paper for the architecture description but did not reproduce its numbers, because the design point's array and battery parameters must be transcribed from the paper first. The benchmark remains open.

**Battery 1, PCoE capacity fade.** Chapter 6 fitted the B0005 cell (101 cycles to 80 % at full depth of discharge). The benchmark asks for B0005, B0006 and B0018 together, and the scatter between them defines the tolerance; the other two cells' traces are in the same open dataset and the extension is mechanical.

**Battery 2, Preger cycle life.** The D1 power-law fit reproduces the NMC cycles to 80 % within a factor of 1.7 either way, which is the scatter of the data rather than a failure of the fit. The tolerance has to be set from the data's own repeat cells before the benchmark can pass or fail.

**Battery 3, GomSpace discharge capacities.** Chapter 6's datasheet-anchored OCV curve was fitted to the two published capacities, so it reproduces them by construction. The benchmark becomes independent when a measured discharge curve of the flight cells is available (Chapter 14, Table 14.3).

**Battery 4, PyBaMM.** An electrochemical reference for the equivalent circuit's pulse response [PyBaMM]. Not run in this edition.

**Battery 5, EOSAT-1 state of charge.** A replica of the simulator's battery driven by the simulator's own power history reproduces its state of charge exactly and its voltage to the simulator's 0.02 V noise (Chapter 13, WE13.2). The benchmark guarantees that the tool, when configured with the simulator's parameters, gives the simulator's answer; configured with the equivalent circuit, it gives the answer of Chapter 13's model E.

## C.2 Benchmarks to add

The chapters of this volume produced several checks that belong in the tool's test suite as well:

- the cylindrical eclipse fraction against a point-by-point shadow test, and the closed-form face averages against quadrature (Appendix A.1, A.3), both agreeing to better than 10⁻⁵;
- the radiation fluence interpolation against the worked example of the JPL GaAs handbook, 1.338 × 10¹⁶ against 1.34 × 10¹⁶ e/cm² (Chapter 4) [Anspaugh1996];
- the attribution of the closed-form–simulator difference of Chapter 13, as a regression test that fails if the drive term changes;
- the flasher translation of Chapter 14, recovering a known wing to better than 0.1 %;
- the capacity estimator of Chapter 15, recovering a known 10 % fade to within 1 % in forty orbits.

## C.3 References

- [pvlib] pvlib python contributors, *pvlib python* documentation, v0.16.1. https://pvlib-python.readthedocs.io/en/stable/
- [PyBaMM] Sulzer, V. et al., "Python Battery Mathematical Modelling (PyBaMM)", *J. Open Research Software* 9(1), 2021. doi:10.5334/jors.309.
- [Rojas2020] Rojas, J. J., Takashi, Y. & Cho, M., "A Lean Satellite Electrical Power System with Direct Energy Transfer and Bus Voltage Regulation Based on a Bi-Directional Buck Converter", *Aerospace* 7(7), 94, 2020. doi:10.3390/aerospace7070094.
- [Preger2020] Preger, Y. et al., "Degradation of Commercial Lithium-Ion Cells as a Function of Chemistry and Cycling Conditions", *J. Electrochem. Soc.* 167, 120532, 2020. doi:10.1149/1945-7111/abae37.
- [PCoE-battery] Saha, B. & Goebel, K., "Battery Data Set", NASA Prognostics Data Repository, NASA Ames Research Center, 2007.
- [SoA2026] Yost, B. D. et al., *State-of-the-Art Small Spacecraft Technology*, NASA/TP−20260003140, 2026, ch. 3.
- [Anspaugh1996] Anspaugh, B. E., *GaAs Solar Cell Radiation Handbook*, JPL Publication 96-9, 1996. https://ntrs.nasa.gov/citations/19970010878
- [D1] Newland, F., *Concurrent Spacecraft Design*, open space book series D1, CC BY 4.0, chapter 9.

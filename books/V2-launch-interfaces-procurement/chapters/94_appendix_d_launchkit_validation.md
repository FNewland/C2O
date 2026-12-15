# Appendix D — launchkit Validation Cases

The open space book series puts the engineering arithmetic of each volume into small MIT-licensed tools in the C2O repository, so that a reader can run the same calculation on another spacecraft (Using this book with the C2O tools, in the front matter). This volume's tool is `launchkit`, proposed with four modules: `dispenser` for checking a CubeSat against a dispenser's limits, `pressure` for classifying a pressurised system and its proof and burst factors, `sepgeo` for relative motion after separation, and `levels` for random-vibration spectra. The series tool map lists the dispenser and interface part as tool T19, `launch_if`, owned by this volume, and the vibration arithmetic as tool T5, `testlevels`, owned by V1, *Assembly, Integration and Test*.

At the time of this edition `launchkit` is not built. `testlevels` is, and this volume uses it for its vibration numbers, as the plan foresaw: `levels` is dropped and its benchmarks are offered to `testlevels`, which already reproduces them. For the other three modules this appendix runs the benchmark cases with the reference implementations that exist, the volume's own analysis scripts, so that the cases are defined, checked and ready for the tool when it is written. A tool may not be used to close a verification item until its benchmarks pass, and the cases below are the ones `launchkit` will have to pass.

## D.1 The cases and their results

`analysis/appD_validation.py` runs the baseline script and reads the results of the chapter scripts, then evaluates each case against its expected value and tolerance. Table D.1 is its output.

**Table D.1** — Validation cases for the `launchkit` modules and for `levels` through `c2o_testlevels`, with the reference implementation that ran each. All 21 cases pass.

| Module | Case | Source of the expected value | Expected | Obtained | Tolerance | Run by |
|---|---|---|---|---|---|---|
| dispenser | EOSAT-1 margin to CDS Rev 14.1 6U (12.00 kg) | [CDS14] Table 1; H1b | −0.378 kg | −0.378 kg | 0.005 kg | `00_baseline_check` |
| dispenser | Margin to EXOpod Nova 6UXL (16.0 kg) | [EXONOVA] Table 1; H1c | 3.622 kg | 3.622 kg | 0.005 kg | `00_baseline_check` |
| dispenser | Margin to J-SSOD W6U at 366.0 mm (10.8 kg) | [JSSOD-ICD 2.1.5]; H1d | −1.578 kg | −1.578 kg | 0.005 kg | `00_baseline_check` |
| dispenser | J-SSOD W6U limit at 366.0 mm from the 115 kg/m² ballistic number, truncated to 0.1 kg | [JSSOD-ICD 2.1.5(2)] | 10.8 kg | 10.8 kg | exact | `00_baseline_check` |
| dispenser | Bus length minus 6UXL rail (365.9 ± 0.5 mm) | [EXONOVA] Table 1 | 0.1 mm | 0.1 mm | 0.05 mm | `ch04_dispenser_fit` |
| dispenser | CG offset in EOSAT-1 Y (5.1 mm) as a share of the mapped ±45 mm box | [CDS14] Table 2, [EXONOVA] Table 2 | 11.3 % | 11.3 % | 0.05 % | `ch04_dispenser_fit` |
| pressure | Blowdown end pressure of the former tank | former `prop.yaml` 9.33 bar (`_former_prop.py`) | 9.33 bar | 9.33 bar | 0.005 bar | `00_baseline_check` |
| pressure | Isentropic energy below the expansion-to-vacuum bound | Analytic limit (Appendix C.2) | true | true | — | `00_baseline_check` |
| pressure | Isentropic energy below the isothermal bound | Analytic limit (Appendix C.2) | true | true | — | `00_baseline_check` |
| pressure | Threshold logic of the rideshare guide on three cases | [SXRPUG] Table 5-7 | 3 correct | 3 correct | exact | `appD_validation` |
| pressure | Load pressure giving MEOP of 100 psid at 50 °C | [SXRPUG] Table 5-7; Chapter 9 | 7.0 bar | 7.0 bar | 0.05 bar | `ch09_pressure` |
| sepgeo | CW against two-body, along-track 1.5 m/s at 45 min | TOOLS.md, < 0.1 % | 0 % | 0.032 % | 0.1 % | `ch13_separation` |
| sepgeo | Along-track drift per orbit, $6\pi\Delta v/n$, against two-body | CW limit | 25.51 km | 25.53 km | 0.05 km | `ch13_separation` |
| sepgeo | Period change per m/s | O1 Chapter 14 (2.2 s) | 2.2 s | 2.23 s | 0.05 s | `ch13_separation` |
| sepgeo | Radial impulse returns after one period (two-body minimum range) | CW closed ellipse | 0 m | 2.5 m | 3.0 m | `ch13_separation` |
| sepgeo | Station passes against the simulator's propagator (largest AOS difference, 12 h) | `smo_common` contact windows | 0 s | 12 s | 20 s | `ch13_separation` |
| levels | SpaceX rideshare MPE overall level | [SXRPUG] Table 4-6, 5.57 grms | 5.57 grms | 5.568 grms | 0.005 grms | `c2o_testlevels` |
| levels | GEVS workmanship overall level | [GEVS], 6.8 grms | 6.8 grms | 6.784 grms | 0.05 grms | `c2o_testlevels` |
| levels | Protoflight envelope of MPE + 3 dB and GEVS workmanship | Series baseline, 8.19 grms | 8.19 grms | 8.189 grms | 0.005 grms | `c2o_testlevels` |
| levels | Own log–log integration of the MPE | [SXRPUG] Table 4-6 | 5.57 grms | 5.57 grms | 0.005 grms | `00_baseline_check` |
| levels | Closed form against trapezoid, same MPE | Second method (Appendix C.3) | 5.57 grms | 5.57 grms | 0.01 grms | `00_baseline_check` |

*[Source: `analysis/appD_validation.py`, `analysis/appD_results.json`]*

## D.2 What the cases test

**dispenser.** The three margin cases are simple subtractions, and the fourth recomputes the J-SSOD W6U limit from the document's own ballistic-number rule, and the point of them is the data: a dispenser library with each limit tied to the clause it comes from, so that a change in a dispenser's specification changes one line of YAML. The length and centre-of-gravity cases test the mapping between a dispenser's axes and the spacecraft's, which is where hand calculations go wrong: both share Z as the rail axis, but the dispenser's ±45 mm and ±20 mm limits apply to EOSAT-1's Y and X respectively (Chapter 4).

**pressure.** The blowdown case checks the ideal-gas model against an independent number already in the configuration. The two bound cases check the stored-energy formula against its limits rather than against a single value, which catches a wrong exponent or a units slip. The threshold case feeds three combinations of MEOP and energy through the classification logic and checks that each lands in the right class; the last case inverts the problem and finds the load pressure that would keep EOSAT-1's tank under the 100 psid threshold. One case is still missing: a published worked stored-energy example from an open range-safety document, which this edition could not locate and verify.

**sepgeo.** CW against two-body is the main test, run at the 45-minute timer where the along-track case has the largest separation. The drift, period and radial-return cases test the closed-form limits that a user is most likely to quote. The pass-list case compares the book's own SGP4 station geometry with the simulator's, run as a separate program on the same configuration; 12 s is the combined effect of the 10 s time steps and the simulator's spherical-Earth station coordinates.

**levels.** The published overall levels of the SpaceX MPE and the GEVS workmanship spectrum, and the series baseline's protoflight envelope, are reproduced by `c2o_testlevels` and by this volume's own integration. These cases are already in the tool's benchmark set.

## D.3 Building launchkit

When `launchkit` is written, each case in Table D.1 becomes a benchmark file in the tool's `benchmarks/` folder, in the series format (inputs, expected value, tolerance, citation, date checked), and `pytest` runs them. The analysis scripts of this volume will then be re-run through the tool and their outputs compared line by line, so that the book and the tool check each other. Until then the scripts are the reference implementation, and the cases above are their test suite.

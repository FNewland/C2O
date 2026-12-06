# Appendix A — The Test-Level Tool and Its Validation

Chapters 3, 9, 10 and 14 derive EOSAT-1's test levels, durations and retest counts with a small set of functions. The C2O tool map assigns these functions to a shared package, `tools/testlevels/` (tool T5, `c2o_testlevels`, MIT licence), owned by this volume and used by S1, *Spacecraft Structures*, and S2, *Spacecraft Thermal Control*, so that the three volumes cannot disagree about EOSAT-1's qualification or acceptance numbers. The chapters of this edition were drafted with prototype functions in the volume's `analysis/` folder, chiefly `ch03_test_levels.py` (random and sine vibration, quasi-static loads, thermal-vacuum temperatures and durations) and `ch14_retest_cycles.py` (the GEVS rework rules); the package was built alongside the edition from the same methods, with its level tables as data files. This appendix documents both, the benchmark cases they reproduce, and the cross-check that shows they give the same numbers.

## A.1 What the functions do

**Table A.1** — Test-level functions in the prototype, with the chapter that uses each.

| Function (script) | What it computes | Method | Used in |
|---|---|---|---|
| `slope_profile`, `grms` (`ch03_test_levels.py`) | ASD break points from a plateau and dB/oct slopes; overall grms | Exact log–log segment integration (Appendix D.1) | Ch. 3, 4, 9 |
| `asd_at`, `envelope`, `grms_fn` | ASD at any frequency; envelope of MPE + 3 dB and GEVS workmanship; numerical grms | Log interpolation; dense logarithmic grid with the trapezoidal rule | Ch. 3, 9 |
| `part_b` | P95/50 from a small sample of flight measurements | Normal tolerance factor on log ASD at 50 % confidence | Ch. 3 |
| `part_d` | Sine sweep time, displacement demand, crossover frequency; quasi-static forces with test factor | $d = a/\omega^2$; $f_c = \sqrt{a/d}/2\pi$; $F = m n g_0$ (Appendix D.4) | Ch. 3, 4, 9 |
| `part_e` | Protoflight TVAC temperatures from predicted ranges; margins to ratings and MCS limits; cycle and campaign duration | GEVS ±10 °C on predicted ranges (equal to ECSS acceptance 5 °C + qualification 5 °C), which Chapter 10 extends to ±15 °C on calculated ranges capped at the allowable range (V1-DR-04); $t = 2\Delta T/\dot{T} + 2(t_{dwell} + t_{test})$ as a first estimate | Ch. 3, 10, 14 |
| `gevs_minimum`, `cycle_h` (`ch14_retest_cycles.py`) | Minimum unit and higher-level TVAC cycles after rework by the level at which the failure occurred; option costs in chamber hours | Rule table of GEVS §2.6.2.2.2; cycle formula as above | Ch. 14 |
| `ch91_testlevels_validation.py` | Runs every benchmark of Table A.2 and exits non-zero if any fails | Regression test | This appendix |

In the prototypes the inputs are named constants with their source in a comment beside each value: the GEVS spectra (Tables 2.4-3 and 2.4-4), the SpaceX rideshare MPE (Table 4-6) and sine MPE (Table 4-2), the series-baseline quasi-static factors, and the predicted temperature ranges of V1-X06. The package follows the tool-map rule that the code holds no levels: every factor, margin, duration, cycle count and spectrum of GEVS, ECSS-E-ST-10-03, NASA-STD-7003 and LSP-REQ-317.01 is a row in a standard file with its clause and a verification status, and the launch environment (the SpaceX values used here) is user input in `examples/eosat1/`.

## A.2 Command line and input files

The package's command is `c2o-testlevels`, with sub-commands for random, sine, shock and thermal cases, quick calculations (`grms`, `miles`, `crossover`), a listing of the standard files and `validate`, which prints the benchmark table; every sub-command takes `--input case.yaml`, `--format md|json|yaml` and `--out`, and exits with status 1 when a check fails (`tools/testlevels/README.md`). It runs without installation by putting `tools/testlevels/src` on the Python path. A random case file for EOSAT-1 reads, in outline:

```yaml
schema: c2o.testlevels.random/1
environment: spx_rpug_v11_environment.yaml     # MPE break points, 5.57 grms published
standard: gevs
models: [protoflight]
workmanship_floor: true                       # envelope with GEVS Table 2.4-4
duration_s: 60
```

The GEVS rework rule of Chapter 14 is not yet in the package; it remains in `ch14_retest_cycles.py` as the function `gevs_minimum`, and adding it, with the branch benchmarks of Table A.2, is the first request V1 makes of the package. A rework case would read:

```yaml
schema: c2o.testlevels.tvac_rework/1
rule: "GSFC-STD-7000B §2.6.2.2.2"
failure_level: system
hardware: system
system_testing_remaining: true
planned_system_cycles: 4
failed_cycle: 2
unit_cycles_before: 8
```

## A.3 Benchmarks

Every method that closes a verification item must reproduce at least one published open case (tool map principle 6). Table A.2 lists the benchmarks that V1's validation script runs on the prototype functions. The vibration benchmarks are the overall levels GEVS and the SpaceX guide print beside their spectra, which the functions recompute from the break points alone; the sine benchmark is the worked value of D1, *Concurrent Spacecraft Design*, Chapter 14; and the rework benchmarks are the five branches of the GEVS rule table.

**Table A.2** — Validation of the test-level functions. All 14 cases pass.

| # | Case | Source | Computed | Published | Tolerance |
|---|---|---|---|---|---|
| 1 | Component minimum workmanship random, overall | GEVS Table 2.4-4 | 6.789 grms | 6.8 grms | ± 0.05 |
| 2 | Generalised component qualification random (≤ 22.7 kg) | GEVS Table 2.4-3 | 14.12 grms | 14.1 grms | ± 0.05 |
| 3 | Generalised component acceptance random | GEVS Table 2.4-3 | 9.988 grms | 10.0 grms | ± 0.05 |
| 4 | Rideshare random MPE (P95/50) | SPX-RPUG v11 Table 4-6 | 5.568 grms | 5.57 grms | ± 0.005 |
| 5 | Teaching protoflight level (workmanship + 3 dB) | D1 Ch. 14 | 9.601 grms | 9.6 grms | ± 0.05 |
| 6 | Qualification/acceptance ratio for +3 dB | identity √2 | 1.414 | 1.414 | ± 0.001 |
| 7 | Sine crossover, 1.25 g at 12.5 mm 0-pk | D1 Ch. 14 §14.3.2 | 4.984 Hz | 4.98 Hz | ± 0.01 |
| 8 | Sine sweep time 5–100 Hz at 4 oct/min | log₂(20)/4 | 1.08 min | 1.08 min | ± 0.005 |
| 9 | EOSAT-1 envelope, break-point closed form against numerical | internal consistency | 8.189 grms | 8.189 grms | ± 0.001 |
| 10 | TVAC rework: unit-level failure | GEVS §2.6.2.2.2 | repeat all unit TVAC | repeat all unit TVAC | exact |
| 11 | TVAC rework: subsystem failure, subsystem testing remaining | GEVS §2.6.2.2.2 | 4 unit + 2 subsystem | 4 + 2 | exact |
| 12 | TVAC rework: subsystem failure, none remaining | GEVS §2.6.2.2.2 | 8 unit | 8 | exact |
| 13 | TVAC rework: system failure, system testing remaining | GEVS §2.6.2.2.2 | 6 unit + 2 system | 6 + 2 | exact |
| 14 | TVAC rework: system failure, none remaining | GEVS §2.6.2.2.2 | 10 unit | 10 | exact |

*[Source: analysis/ch91_testlevels_validation.py; GEVS; SPX-RPUG; D1 Ch. 14]*

The package carries its own validation: thirteen benchmark files (the GEVS and SpaceX overall levels above, closed-form flat and sloped spectra, and EOSAT-1 consistency cases) and fifteen independent-route checks, run by 96 tests that all pass (`tools/testlevels/VALIDATION.md`). As a second route for this appendix, the validation script also computes the same quantities with the package and compares them with the prototype: the four published spectra, the EOSAT-1 protoflight envelope (8.1889 grms by both), Miles' equation at 150 Hz and the D1 crossover frequency agree to a relative difference of 1.0 × 10⁻¹⁰.

The tolerances are set by the precision of the published value: GEVS prints its overall levels to one decimal, so a computed 6.789 grms against a printed 6.8 grms counts as agreement; the 0.16 % difference is rounding in the published value. Two benchmarks test internal consistency rather than an external value, which is weaker evidence, and are listed separately for that reason: the qualification/acceptance ratio checks the dB arithmetic, and the envelope case checks that the break-point table the chapters print integrates to the same overall level as the dense numerical envelope.

## A.4 Independent checks beyond the benchmarks

Each derived EOSAT-1 number in Chapters 3, 9 and 10 also has a second route recorded in the chapter number logs. The ones that rest on the functions of this appendix are:

- the protoflight envelope, 8.19 grms, lies between its larger parent (7.87 grms, MPE + 3 dB) and the root-sum-square of the two parents (10.40 grms), as an envelope must (NUMBERS H1.5);
- the displacement demand at 5 Hz, 18.6 mm, is reproduced through the velocity amplitude (Appendix D.4);
- the linear TVAC cycle formula gives the same 12.19 h in the baseline script, `ch03_test_levels.py` and the retest script (NUMBERS H4.7); Chapter 10 then replaces it with the 21.7 h cycle of the full thermal network, because the formula ignores the lag of the spacecraft behind the chamber, and the retest script reads that value from the Chapter 10 output;
- the radiative time constant and settling time of the chamber are checked against the nonlinear equation integrated numerically (Appendix D.5).

## A.5 What the package must add for V1

The package already covers random, sine, shock and thermal levels, GEVS and ECSS temperature ladders with the uncertainty allowance of Chapter 10, cycle counts and durations, tolerance bands and the conversion of a random level to a shock response spectrum. For V1 it needs three additions: the GEVS rework rule of §2.6.2.2.2 and the vibration retest of §2.4.2.8 (Chapter 14), with the branch benchmarks of Table A.2; a cycle duration taken from a thermal-network transient rather than the linear formula, which Chapter 10 showed underestimates an EOSAT-1 cycle by almost half (the network itself belongs to tool T6, `thermnet`); and a test-specification section generated for the templates of Appendix C. When those exist, the chapters' prototype calls can be replaced by package calls without changing any number in the book, which is what the cross-check above is for.

---

## References

1. NASA Goddard Space Flight Center, *General Environmental Verification Standard*, GSFC-STD-7000B, 28 April 2021, Tables 2.2-2, 2.4-3, 2.4-4, §2.6.2.2.2 and Appendix B. [https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf](https://standards.nasa.gov/sites/default/files/standards/GSFC/B/0/gsfc-std-7000b_signature_cycle_04_28_2021_fixed_links.pdf)
2. Space Exploration Technologies Corp., *Rideshare Payload User's Guide*, Version 11, August 2026, Tables 4-2 and 4-6. [https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf](https://storage.googleapis.com/rideshare-static/Rideshare_Payload_Users_Guide.pdf)
3. ECSS, *Space engineering — Testing*, ECSS-E-ST-10-03C Rev.1, 31 May 2022. [https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/](https://ecss.nl/standard/ecss-e-st-10-03c-rev-1-testing-31-may-2022/)
4. Newland, F., *Concurrent Spacecraft Design*, open textbook (CC BY 4.0), 2027, Chapter 14.

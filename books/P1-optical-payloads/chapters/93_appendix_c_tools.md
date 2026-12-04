# Appendix C — Using the C2O imager tools

The series' drafting brief asks each volume to use open engineering tools for its worked examples and to publish their validation cases. This appendix records what software this edition of *Optical Payloads* actually used, how to run it, and the validation evidence that the planned optical-payload tool must reproduce. At the time of writing, `tools/` contains the shared core (`c2o_core`) and the test-levels tool (`testlevels`); the optical-payload budget tool proposed in this volume's `TOOLS.md` as `eo_imager`, and listed in the series tool map as T15 `optpay`, has not been built. The book's analysis scripts therefore carry the imager equations themselves, and the validation table of §C.3 is both the evidence that those scripts are right and the acceptance test for the tool when it is written.

## C.1 What the worked examples use

Table C.1 maps the worked examples to the scripts and tools they use.

**Table C.1** — Software used by the worked examples and problems.

| Software | Licence | Used in | For |
|---|---|---|---|
| Volume analysis scripts, `books/P1-optical-payloads/analysis/*.py` | CC BY 4.0 with the book | every chapter | every computed number; each writes a JSON file and is logged in `NUMBERS.md` or `analysis/NUMBERS_chNN.md` |
| `tools/testlevels` (C2O tool T5) | MIT | Ch. 12 WE 12.3; Ch. 13 §13.3, WE 13.3 | random test level from the launch MPE with GEVS margin and workmanship envelope; Miles' equation and the exact SDOF integral; GEVS and ECSS thermal test ranges |
| `sim/` payload model (`payload_basic.py`), TCS model (`tcs_basic.py`), planner (`smo_planner`) | GPL-3.0 | Ch. 5, 10, 12, 14 | modes, calibration state machine, cooler authority law, readiness and limits, imaging constraints |
| SpaceCDF `spacecdf_common.physics.payload_sizing` | MIT | Ch. 1, 3 | first-cut GSD, swath and sizing that D1 readers know, compared with the configured instrument |
| numpy, scipy, matplotlib, PyYAML | BSD / PSF-compatible | all scripts | numerics, figures, configuration reading |

## C.2 Running the scripts and the test-levels tool

From the repository root:

```
python3 books/P1-optical-payloads/analysis/00_baseline_check.py      # H1-H6, writes 00_baseline_check.json
python3 books/P1-optical-payloads/analysis/ch12_structure.py         # uses tools/testlevels in place
python3 books/P1-optical-payloads/figures/scripts/fig_P1_12_4_baffle.py
```

No installation is needed: scripts that use `testlevels` put `tools/testlevels/src` and `tools/c2o_core/src` on the Python path themselves. To install the tool and run its own tests and validation report:

```
pip install -e tools/c2o_core -e tools/testlevels
pytest tools/testlevels/tests
c2o-testlevels validate --report md
```

The tool keeps every margin, factor and spectrum in standard files under `src/c2o_testlevels/data/` (GEVS, ECSS-E-ST-10-03, NASA-STD-7003A, LSP-REQ-317.01) with the clause each comes from; the launch environment is user input, and the EOSAT-1 example reads the SpaceX rideshare values that S1 and V1 also use. That arrangement is why the protoflight random level of 8.19 grms in Chapters 12 and 13 is the same number as in S1 and V1.

A script for a different instrument is made by copying a chapter script and editing the inputs at its top: each script names its configuration inputs, its extensions and its assumptions separately, in that order.

## C.3 Validation cases for the optical-payload tool

`TOOLS.md` §2.1 lists seven open, citable benchmarks that `eo_imager` must pass. Table C.2 gives, for each, the value this book's scripts produce and the reference it is checked against. When the tool is written, each row becomes a test that reproduces the script value within the stated tolerance.

**Table C.2** — Validation cases for the optical-payload tool, with the results of this volume's scripts.

| # | Case | Reference value | Script value | Tolerance | Script |
|---|---|---|---|---|---|
| 1 | Diffraction MTF of a circular pupil at EOSAT-1's Nyquist frequency, 443 and 865 nm: closed form vs numerical | closed form 0.8567 / 0.7219 | numerical autocorrelation 0.8568 / 0.7220; direct overlap integral 0.8568 / 0.7220 | 1 × 10⁻⁴ | `00_baseline_check.py` H4; `ch13_test_uncertainty.py` U1 |
| 2a | EMVA 1288 linear SNR model, limiting case: read and dark noise set to zero | √S = 106.7 (443 nm) | full model 103.8; limit reproduced | exact | `00_baseline_check.py` H3 |
| 2b | EMVA 1288 photon-transfer recovery from synthetic data | K = 0.1024 DN/e⁻, σ_d = 25.0 e⁻, η = 0.60 | K −0.139 %, σ_d 24.95 e⁻, η 0.6008 (Ch. 5); K −0.039 % over 500 runs (Ch. 13) | within Monte Carlo scatter | `ch05_detector.py` D3; `ch13_ptc_plan.py` P2 |
| 3 | Unit handling: IOCCG-13 and PACE SDT express Ltyp in different units | 70.2 W m⁻² µm⁻¹ sr⁻¹ = 7.02 mW cm⁻² µm⁻¹ sr⁻¹ (443 nm) | 7.02 | exact (×0.1) | `ch06_radiometry.py` R1 (WE 6.4) |
| 4 | Slanted-edge MTF on a synthetic edge of known MTF (Kohm's bias calibration) | true Nyquist MTF 0.3281 (865 nm), edge angle 5.0° | estimate 0.3078 ± 0.0205 over 40 trials (bias −0.0203); fitted angle 4.989° | bias stated and corrected | `ch07_mtf_budget.py` M8 |
| 5 | Geometry against the payload manual (06 §2.2) at 503 / 513 / 530 km | GSD ~32.7 / 33.4 / 34.5 m; swath ~268 / 273 / 283 km | GSD 32.74 / 33.39 / 34.50 m; flat swath 268.2 / 273.5 / 282.6 km (spherical 269.0 / 274.3 / 283.5 km) | rounding of the manual | `ch02_geometry.py` WE 2.1 |
| 6 | Revisit: coverage-fraction estimate vs ground-track simulation | 9.40 d (coverage fraction) | 9.39 d (720 targets, 50 days); 4 d and 21 d gaps sum to the 25-day repeat | 1 % | `00_baseline_check.py` H5; `ch02_revisit.py` |
| 7 | Data volume: frame size against the configuration's own statement | 100.7 MB (`payload.yaml` comment) | 100 663 296 bytes = 100.66 MB | exact | `00_baseline_check.py` H2; `ch11_data_chain.py` A |

*[Source: the scripts named; references KOHM2004, EMVA1288-L, IOCCG-13, PACE-SDT, manual 06]*

Two cases are not yet complete. The CCSDS 121 round trip with `libaec` (case 7's second half in `TOOLS.md`) was not run, because the library is not installed in the drafting environment; Chapter 11 estimated entropy and Rice-coded bits per sample with its own implementation on synthetic scenes and records that limitation. The comparison of the revisit simulation with the planner's own opportunity list (case 6's second half) remains for the tool, which can call `smo_planner` directly.

## C.4 What the tool should add

The scripts were written chapter by chapter; a tool unifies them behind one input file. The minimum the tool needs, from what the chapters used:

- **Inputs.** A YAML instrument description: orbit (altitude or TLE), optics (focal length, f-number, transmittance per band, aberration factor or Zernike set), detector (format, pitch, QE per band, read noise, full well, dark rate and doubling temperature, ADC bits, TDI stages), bands (centre, width, Ltyp and Lmax), operations (integration time, line rate, aggregation), pointing (jitter, smear, pointing error) and data (compression ratio, packet overheads, downlink rate). EOSAT-1 ships as an example generated from the configuration plus `EOSAT1_EXTENSIONS.md`, with each extension labelled.
- **Methods.** The derivations of Appendix B: spherical-Earth geometry and line rate (B.1–B.2), coverage and revisit (B.3), the camera equation by both routes (B.4), the EMVA SNR model (B.5), the MTF chain including defocus (B.6), geolocation (B.7), data volume, and the slanted-edge estimator with synthetic-edge bias calibration.
- **Outputs.** A budget report in Markdown and JSON with every value carrying its inputs' provenance, and a non-zero exit status when a requirement (for example PLR-05's SNR or PLR-08's MTF) is not met, so that a change to the EOSAT-1 configuration that breaks the instrument fails a continuous-integration check.
- **Boundary with other tools.** Thermal and structural interface numbers stay with `thermnet` (S2) and `struct` (S1); test levels with `testlevels`; pointing and jitter predictions with `adcsbud` (S4); detector radiation damage with `radenv` (D3). The optical tool takes their outputs as inputs.

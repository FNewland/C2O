# Appendix C — Analysis Scripts, the Payload Tool Module and Validation Cases

Every computed number in this book comes from a script in the volume's `analysis/` folder, and every figure from a script in `figures/scripts/`. This appendix explains how the scripts are organised and run, describes the payload-analysis tool that the C2O tool map plans for this volume, and lists the validation cases: the published benchmarks and independent checks against which the book's models were tested.

The planning documents of this volume proposed two stand-alone packages, `tools/rfpayload/` and `tools/geoloc/`. The C2O tool map has since assigned the spacecraft-side link budget and antenna work to a shared tool, T14 `sclink`, owned by S8, *Spacecraft Communications*, with this volume contributing a receiver-sensitivity and detection-probability module instead of a separate package [`tools/TOOL_MAP.md`]. At the time of writing `sclink` does not exist, so the chapter scripts are the reference implementation of everything the module will contain, and the validation cases below are the tests the module will have to pass. The one existing C2O tool used in this book is `tools/testlevels` (tool T5), which supplies the thermal-vacuum test temperatures of Chapter 14.

---

## C.1 Running the scripts

The scripts need Python 3.10 or later with `numpy`, `scipy`, `matplotlib`, `pyyaml` and, for the orbit work of Chapters 2, 5–8, 10, 11 and 15, the MIT-licensed `sgp4` package. They read the EOSAT-1 configuration in `sim/configs/eosat1/` as YAML data and never import code from the simulator, which is published under the GPL; where the simulator offers a function (its orbit propagator, its planner, its signal pipeline), the volume reimplements the part it needs so that the analysis can be released under the book's own licence.

Each script prints its results and writes a JSON file of the same name; figure scripts read those JSON files. From the volume folder:

```
python3 analysis/00_baseline_check.py          # headline numbers H1-H6
python3 analysis/ch13_sar_feasibility.py        # one chapter's numbers
python3 figures/scripts/fig_P2_13_2_energy.py   # one figure
```

Chapter 14's packet-error-rate simulation (`ch14_per_curve.py`) draws 1500 bursts at each of 17 C/N steps and runs in under a minute; all random draws are seeded, so a rerun reproduces the book's numbers exactly. The scripts of Chapters 5–8 and 15 share an SGP4 helper, `analysis/ch05_orbit_util.py`, which propagates the EOSAT-1 TLE and computes look angles from the stations in `orbit.yaml`.

Each chapter's numbers are recorded in `analysis/NUMBERS_chNN.md` with the script, the inputs (configuration, O1 number log, extension or stated assumption) and the independent check. A reviewer who changes an input reruns the script and compares its output with the table.

---

## C.2 Script map

Table C.1 maps each chapter to its scripts and outputs.

**Table C.1** — Analysis scripts by chapter.

| Chapter | Scripts | Main outputs |
|---|---|---|
| Baseline | `00_baseline_check.py` | H1 AIS link, H2 footprint, H3 Doppler, H4 ADS-B, H5 data volume, H6 power |
| 1 | `ch01_resource_envelope.py` | Resource envelope of EOSAT-1/AIS |
| 2 | `ch02_link_budget.py`, `ch02_cascade.py`, `ch02_doppler.py` | Link budget nadir to horizon, Friis cascade, Doppler curves by SGP4 |
| 3 | `ch03_antennas.py`, `ch03_fov_clearance.py` | Monopole patterns over the footprint, isoflux, field-of-view clearance |
| 4 | `ch04_front_end.py` | Blocking, intermodulation, spur search, pre-LNA filter |
| 5 | `ch05_adc_sdr.py`, `ch05_orbit_util.py` | Bandpass sampling, ADC sizing, DDC/CIC, SDR power, contact-based downlink capacity |
| 6 | `ch06_ais.py` | AIS collision model, detection probability, diversity, Arctic revisit and latency |
| 7 | `ch07_adsb.py` | ADS-B link, garbling, CRC-24 and CPR decoding, PPM detection |
| 8 | `ch08_geoloc.py` | Energy detector, spectrum survey, Doppler positioning, TDOA/FDOA and CRLB |
| 9 | `ch09_radiometer.py`, `ch09_calibration_rfi.py` | NEΔT, footprint and swath, calibration budget, RS.2017 thresholds |
| 10 | `ch10_occultation_count.py`, `ch10_abel_limb.py` | Occultation counts, Abel inversion, limb budget |
| 11 | `ch11_gnssr.py` | Specular points, DDM, reflectometry SNR |
| 12 | `ch12_sar.py`, `ch12_point_target.py` | SAR geometry, resolution, PRF timing, NESZ, point-target simulation |
| 13 | `ch13_sar_feasibility.py` | SAR take on the EOSAT-1 battery, antenna area, data volume |
| 14 | `ch14_yfactor.py`, `ch14_per_curve.py` | Y-factor and its uncertainty, TVAC ranges via `tools/testlevels`, AIS PER curve |
| 15 | `ch15_day_plan.py` | Day plan, latency, housekeeping limits |
| A, B | `app_reference_tables.py` | Reference tables, field-width checks |

---

## C.3 The planned payload module of `sclink`

The module gathers the payload-side models that this book derives, with YAML inputs that mirror the scripts' assumptions blocks. The interface below is a proposal for S8 and the tool map's owner to settle.

**Inputs.** An `orbit` block (altitude and Earth radius, or a path to `orbit.yaml`); an `emitter` block (power, feeder loss, gain, frequency, bandwidth, polarisation); a `receiver` block (antenna gain or pattern, a cascade as a list of stages with gain, noise figure or loss and intercept points, antenna temperature, required C/N or a PER curve); a `traffic` block (ship or aircraft counts and report rates); and blocks for the radiometer and SAR models of Chapters 9 and 12.

**Commands.** One subcommand per model:

```
sclink payload budget   footprint.yaml    # emitter-to-satellite budget nadir to horizon
sclink payload cascade  frontend.yaml     # Friis cascade, T_sys, SFDR
sclink payload ais      detect.yaml       # collision model and detection probability
sclink payload adsb     coverage.yaml     # C/N against range, usable footprint, garbling
sclink payload radiometer channel.yaml    # NEdT, calibration budget
sclink payload sar      timing.yaml       # PRF window, NESZ, minimum area, data rate
```

**Outputs.** Tables in Markdown and JSON, rows in the `NUMBERS.md` format of the series, and figures in the series style. Each result carries its inputs and the validation case that covers the model.

**Licence.** MIT, as all C2O tools; no simulator code is imported.

---

## C.4 Validation cases

Table C.2 lists the cases the book's models were tested against. A benchmark is a published result reproduced by the model from the published inputs; an independent check is a second route to the same number inside the book (a closed form against a simulation, a limiting case, a conservation law). The module must reproduce each case within the stated agreement before it replaces the scripts.

**Table C.2** — Validation cases of the payload models.

| Model | Case | Published or reference value | This book | Agreement | Script |
|---|---|---|---|---|---|
| Emitter-to-satellite link | ITU-R M.2084, 950 km, 1.6 dBi at the horizon | −111.7 dBm | −111.2 dBm | 0.5 dB | `00_baseline_check.py` |
| Path loss | dB chain against linear Friis | — | 0.00 dB difference | exact | `00_baseline_check.py` |
| Footprint area | Closed-form cap against numerical integration | — | relative difference 3 × 10⁻¹³ | exact | `00_baseline_check.py` |
| Doppler | Closed form against SGP4 finite difference | 7.048 km/s | agreement 5 × 10⁻¹⁰ | exact | `ch02_doppler.py` |
| Noise cascade | Noise-factor Friis against noise-temperature Friis | — | 1.0734 dB both | exact | `ch02_cascade.py` |
| Intermodulation | Closed-form IM3 against two-tone FFT simulation | — | agreement 10⁻⁷ dB | exact | `ch04_front_end.py` |
| AIS collisions | ITU-R M.2084 80 %-detection capacity, own formula | 1420 ships | 1405 ships | −1.0 % | `ch06_ais.py` |
| AIS collisions | Same, this book's delay-spread model at 950 km | 1420 ships | 1527 ships | +7.5 % | `ch06_ais.py` |
| AIS collisions | Analytic single-message success against Monte Carlo at 1500 ships | — | 0.0262 / 0.0262 | statistical | `ch06_ais.py` |
| ADS-B link | ITU-R M.2413 noise in 2.6 MHz at 400 K | −108.4 dBm | −108.4 dBm | 0.0 dB | `ch07_adsb.py` |
| ADS-B link | ITU-R M.2413 C/N at 1500 km, 11 dBi | 16.2 dB | 16.16 dB | 0.04 dB | `ch07_adsb.py` |
| Mode S decoding | Published example frame: address, type code, call sign, CPR position | as published | as published | exact | `ch07_adsb.py` |
| Geolocation | Doppler positioning Monte Carlo against CRLB (east / north) | — | ratio 1.00 / 1.11 | statistical | `ch08_geoloc.py` |
| Radiometer | Square-law detector Monte Carlo against $1/\sqrt{B\tau}$ | 0.022361 | 0.022351 | statistical | `ch09_radiometer.py` |
| RFI criteria | ITU-R RS.2017 thresholds from $0.2\,k\,\Delta T_e B$ | published table | within 0.42 dB | rounding | `ch09_calibration_rfi.py` |
| Radio occultation | Abel forward and inverse round trip | — | 0.013 % | numerical | `ch10_abel_limb.py` |
| Radio occultation | Occultation count, simulation against analytic count with GPS fixed | — | 457 / 457 | exact | `ch10_occultation_count.py` |
| Reflectometry | Specular point Snell residual; CYGNSS-like scaling | 8 dB expected | 8.0 dB | 0.03 dB | `ch11_gnssr.py` |
| SAR | ICEYE-class NESZ at 30° [EOP-ICEYE] | better than −17 dB | −17.8 dB | consistent | `ch12_sar.py` |
| SAR | Sentinel-1 IW swath from incidence range [ESA-S1] | 250 km | 274.3 km | +9.7 % | `ch12_sar.py` |
| SAR | Point-target −3 dB widths against 0.886 c/2B and 0.886 L/2 | — | 1.328 / 1.418 m | exact | `ch12_point_target.py` |
| SAR | NESZ by two routes (radar equation, single-pulse SNR times compression gains) | — | SNR 1.000 at NESZ | exact | `ch12_sar.py` |
| Battery model | Energy from the cells against loads plus $I^2R$ | — | balance 0.0 Wh | exact | `ch13_sar_feasibility.py` |
| Y-factor | Inverse formula round trip; Monte Carlo against linear propagation | — | 0.0405 / 0.0405 dB | statistical | `ch14_yfactor.py` |
| PER simulation | CRC-16/X.25 check value of "123456789" | 0x906E | 0x906E | exact | `ch14_per_curve.py` |
| PER simulation | Coherent MSK decision errors against $Q(\sqrt{2E_b/N_0})$ at 4 dB | 0.0125 | 0.0125 | statistical | `ch14_per_curve.py` |
| PER simulation | PER from paired bit errors against measured PER at C/N 10 dB | — | 0.182 / 0.182 | statistical | `ch14_per_curve.py` |
| Day plan | Data closure; HIGH capacity against the Chapter 5 average | 196.4 MB/day | 196.2 MB | 0.1 % | `ch15_day_plan.py` |
| Test temperatures | GEVS protoflight range from an AFT range (tool T5) | GEVS §2.6 | −30 °C to +60 °C for −20 °C to +50 °C | rule | `ch14_yfactor.py` via `tools/testlevels` |

*[Source: `analysis/NUMBERS_ch01.md` to `NUMBERS_ch15.md` and `NUMBERS.md`]*

Three cases agree less closely than the rest, and the chapters explain why. The M.2084 link benchmark reproduces the geometry and path-loss chain but not the report's ship-side line items, which are not published one by one (Chapter 2). The book's AIS collision model includes the spread of arrival times across the footprint, which the report's own formula does not, and lands 7.5 % above the published capacity while the report's formula reproduced from its stated inputs lands 1.0 % below (Chapter 6). The Sentinel-1 swath computed from the published incidence range is 9.7 % wider than the published 250 km, because the published figure is the processed product width while the incidence range is that of the overlapping beams, and the simulator's sphere differs from the ellipsoid at Sentinel-1's latitudes (Chapter 12).

---

## C.5 Using the tool and scripts in teaching

Most problems in the book can be solved by hand and checked with the scripts. A useful exercise pattern is to change one input in a script's assumption block (the ship's EIRP, the PA efficiency, the receive region), rerun it, and explain the change in the output from the equations in the chapter. The figure scripts redraw the book's figures with the new numbers. Because every script records its inputs in its JSON output, a student's run can be compared line by line with the book's.

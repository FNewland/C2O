# c2o_optpay

Tool T15 of `tools/TOOL_MAP.md`: optical payload budgets for volume P1 (*Optical Payloads*),
also used by S4 (pointing and smear) and S6 (data handling). It covers EOSAT-1's four-band
pushbroom (8192 px, 5.5 um, f = 84.5 mm, 12 bit, 244 Hz) and any other pushbroom or frame
imager described in the same YAML form. MIT licence (`tools/LICENSE`).

Python 3.11 or later. Runtime dependencies: `c2o-core` (`tools/c2o_core`), `numpy`, `scipy`,
`pyyaml`, `matplotlib` (figures only). Optional extras `[mtf]` (prysm) and `[optics]`
(rayoptics) are declared for the TOOL_MAP cross-checks but no code uses them yet.

```
pip install -e tools/c2o_core -e tools/optpay          # add --break-system-packages if needed
pytest tools/optpay/tests                              # also runs without installing
c2o-optpay validate --report md > tools/optpay/VALIDATION.md
```

Without installing, a volume's `analysis/` script can put `tools/optpay/src` on `sys.path`;
the package then finds `tools/c2o_core/src` by itself.

## What it does

| Area | Functions | Method |
|---|---|---|
| Geometry | `geometry.ifov`, `gsd_nadir`, `fov_full`, `swath_flat`, `view`, `swath_spherical`, `footprint`, `table_vs_altitude`, `fov_for_swath`, `focal_for_fov`, `geolocation_error` | h p / f; 2 h tan(FOV/2); spherical Earth by the law of sines (view zenith, central angle, slant range); off-nadir sample rho IFOV / cos(gamma) by rho IFOV |
| Along-track sampling | `ground_speed`, `ground_speed_rotating`, `matched_line_rate`, `along_track_spacing`, `smear_pixels`, `strip_length` | v_g = sqrt(mu/r) R/r (via `c2o_core.orbit`); Earth rotation at any latitude of the ascending pass; line rate = v_g / GSD |
| Radiometry | `radiometry.signal_electrons` (routes `etendue`, `paraxial`, `cone`, `spectral`), `photons_from_irradiance`, `snr`, `noise_terms`, `snr_aggregate`, `nedl`, `saturation_radiance`, `integration_for_fill`, `threshold_electrons`, `snr_max`, `dynamic_range`, `reference_radiances` | S = pi L tau A_d t eta lambda dlambda / (4 N^2 h c), or the band integral of L(lambda) tau(lambda) eta(lambda) lambda; EMVA 1288 Release 4.0 linear noise model (shot, dark, read, quantisation K/sqrt 12) |
| MTF | `mtf.diffraction`, `diffraction_numeric`, `detector`, `smear`, `jitter`, `jitter_sine`, `aberration`, `system`, `sigma_for_jitter_mtf`, `smear_for_mtf` | circular-pupil closed form and numerical pupil autocorrelation; sinc footprint and smear; Gaussian and sinusoidal (J0) jitter; aberration as a stated allocation |
| Data | `datavol.raw_rate`, `frame_bits`, `downlink_time`, `daily_capacity`, `compressed`, `items_in_store`, `days_to_fill` | packed samples; volume / (rate x efficiency); compression ratio is an input |
| Cases and CLI | `cases.run_case`, `c2o-optpay` | YAML in, Markdown/JSON/YAML out, `NUMBERS.md` rows, exit status 1 when a check fails |

### Validation status of each method

`c2o-optpay methods` prints the table; `VALIDATION.md` lists every benchmark. A method is
**validated** when a published open case passes, **closed form** when only an exact identity
passes, and an **engineering estimate** otherwise. Two methods are engineering estimates by
design: the system MTF (it multiplies in the aberration allocation P1 A-01 and the jitter
allocation A-02, and only consistency cases check it) and every compressed volume (the
compression ratio is an input, not a prediction). Their numbers are written as `estimated`
NUMBERS rows and may not close a verification item (TOOL_MAP principle 6).

| Method | Published cases (status V, read 2026-12-04 unless stated) |
|---|---|
| GSD, FOV, flat swath | Simera Sense TriScape100 product page (4.75 m, 19.4 km, 2.22 deg at 500 km) |
| Spherical swath and view zenith | NASA MODIS design page (+-55 deg at 705 km gives 2330 km); Sayer et al. 2015, AMT 8, 5277 (edge VZA ~65 deg) |
| Ground speed / line rate | TU Delft AE2104 slides 10 (800 km period 6052.4 s; read by `c2o_core` 2026-12-01, not fetched again) |
| Photons from irradiance | EMVA 1288 Release 4.0 Linear, Eq. 4 (50.34 photons) |
| SNR model | Teledyne FLIR BFS-U3-17S7 (IMX425) EMVA 1288 table: SNR max 42.91 dB, threshold 23.49 e- |
| Diffraction MTF | Imatest "Diffraction and optimum aperture" (MTF 0.9 / 0.5 / 0.3 at 0.0786 / 0.404 / 0.585 of cut-off) |

## Command line

```
c2o-optpay geometry   --input examples/eosat1/eosat1_geometry.yaml [--out DIR]
c2o-optpay radiometry --input examples/eosat1/eosat1_radiometry.yaml     # exits 1 on purpose
c2o-optpay mtf        --input examples/eosat1/eosat1_mtf.yaml --out DIR --plot
c2o-optpay datavol    --input examples/eosat1/eosat1_datavol.yaml
c2o-optpay budget     --input examples/eosat1/eosat1_budget.yaml
c2o-optpay run        --input <any case>                               # dispatch on the schema line
c2o-optpay gsd        --alt "513 km" --pitch "5.5 um" --focal "84.5 mm" --pixels 8192
c2o-optpay mtf-diff   --wavelength "865 nm" --f-number 2.8 --pitch "5.5 um"
c2o-optpay methods
c2o-optpay validate   [--report md|json|yaml]
```

Common options: `--format md|json|yaml`, `--lang en|fr`, `--eosat1 PATH`, `--out DIR`
(writes `<kind>_result.<fmt>` and appends rows to `DIR/NUMBERS.md`), `--plot`. Exit status 1
when a check fails. The EOSAT-1 radiometry example exits 1 on purpose: every band saturates
at the IOCCG-13 Lmax at the nominal 4.098 ms dwell (P1 H3 finding, open question Q3).

### Case files

The instrument is described once (`c2o.optpay.instrument/1`, see the docstring of
`c2o_optpay.instrument`) and referenced by each case with `instrument: <path>` or written
inline. Dimensional values carry units (`"513 km"`, `"70.2 W/m2/um/sr"`, `"7.02 mW/cm2/um/sr"`,
`"4 MiB"`); bare numbers are refused except for dimensionless values and electron counts
(keys ending `_e`, `_e_per_s`). EOSAT-1 values are pulled by reference
(`{eosat1: "subsystems/payload.yaml:focal_length_mm"}`) and P1's extensions by key
(`{eosat1: p1.optics.f_number}`) from the overlay `examples/eosat1/p1_extensions.yaml`, so
every value carries its provenance and extension values are labelled `[EXTENSION]`.

| Schema | Keys (besides `instrument`, `extensions`, `title`, `note`, `checks`) | Checks |
|---|---|---|
| `c2o.optpay.geometry/1` | `altitudes`, `pointing_angles`, `latitudes`, `swath_ruling {swath, altitude}` | `swath_min`, `swath_model flat/spherical`, `gsd_max`, `oversampling_max` |
| `c2o.optpay.radiometry/1` | `levels`, `route`, `integration_times`, `aggregate_cells` | `snr_spec`, `no_saturation [levels]`, `snr_min_full` |
| `c2o.optpay.mtf/1` | `frequencies_px`, `integration_times`, `numeric_check`, `curve_points` | `across_min`, `along_min` |
| `c2o.optpay.datavol/1` | `frames_per_day` or `imaging_time_per_day` | `downlink_closes`, `storage_days_min` |
| `c2o.optpay.budget/1` | sections `geometry`, `radiometry`, `mtf`, `datavol` (each with its own `checks`) | as above |

## EOSAT-1 numbers reproduced

`examples/eosat1/` reproduces, through the tool's API, the numbers of P1's
`analysis/00_baseline_check.py` (H1 to H4, H6), `ch02_geometry.py` (altitude sweep, Earth
rotation, problem 2.1), `ch06_radiometry.py` (NEdL, saturation, dwell for 90 % fill),
`ch07_mtf_budget.py` (MTF at 0.25 / 0.5 / 0.75 cy/px, J0 limit, re-allocation) and
`ch11_data_chain.py` (rates, store, daily capacity). `tests/test_optpay_eosat1_book.py` reads
the scripts' JSON outputs as data and asserts agreement, mostly to 1e-9 relative.

Findings the tool reports or the tests record (the book is not edited):

* **Swath ruling.** At 513 km the optics give 273.5 km, not the 240 km ruled at the retired
  450 km. Restoring 240 km at 513 km needs a 26.33 deg FOV, f = 96.3 mm and gives 29.3 m GSD
  (geometry example, `swath_ruling`).
* **Stored images in the store.** P1 Ch. 11 (`ch11_data_chain.py`, B) prints 5000 courseware
  images in the 20 000 MB store by dividing 20 000 by 4.0, while H2 and O1 use the image as
  4 MiB. With the image as 4 MiB and the store as 20 000 x 10^6 bytes the count is 4768.
  `c2o_core.eosat1` reads `image_size_mb` as 10^6 bytes, so the example writes `"4 MiB"`.
* No other disagreement: all H1 to H6, Ch. 2, 6, 7 and 11 values checked agree.

## How P1, S4 and S6 call it

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "optpay" / "src"))
from c2o_optpay import geometry, radiometry, mtf, datavol
from c2o_optpay.cases import run_case

res = run_case(".../tools/optpay/examples/eosat1/eosat1_radiometry.yaml")
snr_443 = res.data["bands"]["443"]["levels"]["typ"]["snr_full"]        # 103.8
along_865 = mtf.system(0.5, 865e-9, 2.8, 5.5e-6, smear_px=0.864, jitter_px=0.1,
                       aberration_nyq=0.75)["along"]                    # 0.236
```

* **P1** Ch. 1, 2, 3, 6, 7, 11 and Appendix C: replace the closed forms in the analysis scripts
  with these calls; put `c2o-optpay validate --report md` in the validation appendix.
* **S4**: `mtf.jitter`, `mtf.jitter_sine`, `mtf.sigma_for_jitter_mtf`, `geometry.smear_pixels`
  turn a jitter or rate allocation into MTF and back (P1 supplies the allocation, S4 the
  prediction).
* **S6**: `datavol` for the focal-plane rate, frame sizes and store occupancy.

## Licence boundary

No module imports `sim/` code (a test checks for `smo_*` imports and for network modules).
EOSAT-1 configuration values are read through `c2o_core.eosat1` as data. The tests read the
P1 analysis JSON outputs as data and import SpaceCDF's `payload_sizing` (MIT).

## Not yet built

* Revisit and coverage simulation (P1 H5, `ch02_revisit.py`) and Sun-glint geometry: not in
  the T15 spec; they belong with a coverage tool.
* Slanted-edge MTF estimation from an image (P1 TOOLS.md `edge_mtf`, Kohm 2004 benchmark).
* Numerical MTF cross-check with `prysm` and first-order optics with `rayoptics` (TOOL_MAP
  external tools): declared as extras, not wired; the numerical pupil autocorrelation is the
  independent route used instead.
* Compression prediction (CCSDS 121/123 coding of a scene, libaec round trip): the ratio is an
  input, so compressed volumes stay engineering estimates.
* Defocus MTF, TDI, polarisation and stray light; jitter from a PSD (S4 owns the PSD).
* Downlink time against a contact plan from T14 `sclink` (T14 is not built); the daily contact
  time is an input.
* Landsat-8 OLI SNR (Morfitt et al. 2015) as a published SNR case: not used, because the
  paper does not publish every input needed to recompute its SNR.

## Validation

`VALIDATION.md` (generated by `c2o-optpay validate --report md`) lists every benchmark with its
citation and URL, the status of each method and the independent-route checks of the tests.

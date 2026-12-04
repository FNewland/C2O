# P1 Optical Payloads — Tools

What the volume needs from software: what exists in the repository and can be used as it is, and
what a new C2O tool must provide. `tools/TOOL_MAP.md` does not yet exist (checked 2026-12-01; `tools/`
holds only `LICENSE`), so the tools proposed here are **proposals for the editor**, not claims of
ownership. P1 builds nothing in `tools/` until the editor assigns it.

## 1. Existing capabilities used as they are

| Module | What P1 uses it for | Chapters |
|---|---|---|
| `sim/packages/smo-simulator/src/smo_simulator/models/payload_basic.py` (`PayloadBasicModel`) | Modes OFF/STANDBY/IMAGING/CALIBRATION, the capture command, per-band integration time and gain, CCSDS-121/122/123 selector, dark/flat calibration state machine with shutter and lamp preconditions, filter wheel, image catalogue and CRC. Students command it to see what a payload's operating envelope looks like from the ground. | 5, 10, 11, 14 |
| `smo_simulator.models.tcs_basic` (`TCSBasicModel._fpa_achievable_lift_k`) and `subsystems/tcs.yaml: fpa_envelope` | FPA cooler authority, readiness band, cool-down time; input to the dark-signal and thermal-interface chapter. | 5, 12 |
| `smo_simulator.models.aocs_basic` and `subsystems/aocs.yaml` | Pointing error per mode (FINE_POINT 0.007° 1σ), star-tracker noise; input to geolocation (H6) and to the jitter allocation passed to S4. | 7, 14 |
| `sim/packages/smo-planner/src/smo_planner/imaging_planner.py` with `planning/planner.yaml: imaging` | Imaging opportunities, solar-elevation gate (10°), revisit enforcement, off-nadir limit; used to check the volume's revisit simulation (H5) against the planner's own opportunity list. | 2, 14 |
| `sim/tools/pass_gap_analysis.py`, `sim/tools/link_budget_ladder.py`, `sim/tools/power_budget.py` | Contact statistics, HIGH-rung capacity, imaging duty-cycle limits; P1 quotes their outputs through O1's NUMBER_LOG for the data-volume chapter. | 11 |
| `sim/tools/orbit_tools.py` | Orbit propagation for ground-track and Sun-geometry figures. | 2 |
| `design/packages/spacecdf-common/src/spacecdf_common/physics/payload_sizing.py` (`native_gsd_m`, `ground_speed_km_s`, `camera_geometry`, `imaging_chain`, `size_optical_imager`) | SpaceCDF's first-cut sizing, which D1 readers already know. P1 Ch. 1 starts from it and Ch. 3 shows where it stops: `size_optical_imager` takes the larger of a focal-ratio aperture and a diffraction aperture and estimates mass with a parametric relation whose source is not given in the code, so P1 does not reuse its mass/power output. | 1, 3 |

## 2. New C2O tools proposed

### 2.1 `tools/eo_imager/` — electro-optical imager budget tool

**Purpose.** One small package that computes, from a YAML description of an orbit, a telescope, a
detector and a set of bands, the budgets every chapter of P1 works: imaging geometry and coverage,
radiometric signal and SNR, the MTF budget, and data volume. The book's worked examples and problems
run through it, and `analysis/` scripts call it once it exists (until then the scripts carry the same
equations themselves, as `00_baseline_check.py` does).

**Inputs (YAML).** `orbit` (altitude or TLE, inclination, Earth radius), `optics` (focal length,
f-number, transmittance per band, aberration MTF or Zernike set), `detector` (format, pitch, QE per
band, read noise, full well, dark current at temperature with doubling temperature, ADC bits, TDI
stages), `bands` (centre, width, Ltyp/Lmax or a radiance file), `operations` (integration time, line
rate, aggregation sizes), `pointing` (jitter PSD or rms, smear, pointing error), `data`
(compression ratio or a sample image, packet overheads, downlink rate). EOSAT-1 ships as
`examples/eosat1.yaml`, generated from `sim/configs/eosat1/` plus `EOSAT1_EXTENSIONS.md`.

**Method.**
- `geometry`: flat and spherical-Earth GSD and swath, off-nadir GSD growth, velocity-matched line rate
  with Earth rotation, ground-track simulation for revisit and access (as in H5), Sun elevation and
  glint angle along the track.
- `radiometry`: etendue route and exact cone route to electrons per pixel; EMVA 1288 linear SNR with
  dark, read and quantisation noise; NEΔL; aggregation; saturation radiance; SNR versus solar zenith.
- `mtf`: diffraction (closed form and numerical pupil autocorrelation), detector aperture, linear
  smear, Gaussian jitter and sinusoidal vibration, defocus, sampling and aliasing; product MTF and
  MTF × SNR figures of merit.
- `edge_mtf`: slanted-edge MTF estimation from an image (edge detection, super-sampled ESF, LSF,
  FFT), with synthetic-edge generation for bias calibration.
- `datavolume`: raw rate, frame size, compressed size (from a ratio or by calling `libaec` for CCSDS
  121 on a sample), packetisation overhead (CCSDS 133), downlink time against a contact plan.
- CLI: `eo-imager budget examples/eosat1.yaml --report md|json`, `eo-imager edge-mtf image.tif`.

**Validation benchmarks (open and citable).**
1. Diffraction MTF of a circular pupil: closed form against numerical autocorrelation (agreement to
   1 × 10⁻⁴ already shown in H4) and the Rayleigh/Airy relation of [OPENSTAX-UP3].
2. SNR model: [EMVA1288-L] Eq. 21 evaluated on a stated parameter set, reproduced to rounding.
3. Ocean-colour radiometry: IOCCG-13 Table 4.1 and the PACE SDT report Appendix II give the same
   Ltyp per band in different units (70.2 W m⁻² µm⁻¹ sr⁻¹ = 7.02 mW cm⁻² µm⁻¹ sr⁻¹ at 443 nm); the unit
   handling test reproduces both [IOCCG-13], [PACE-SDT].
4. Slanted edge: reproduce Kohm's synthetic-edge procedure (known Gaussian MTF, recovered within the
   stated bias) [KOHM2004].
5. Geometry: EOSAT-1 GSD/swath against `manual/06_payload.md` §2.2 (32.7/33.4/34.5 m and
   268/273/283 km at 503/513/530 km) and HawkEye's ~120 m GSD from its published orbit and optics when
   these are verified [HAWKEYE].
6. Revisit: analytic coverage fraction against the ground-track simulation (9.40 d against 9.39 d in
   H5) and against `smo_planner.imaging_planner` opportunity lists over the same 25-day cycle.
7. Data volume: CCSDS 121 round trip with `libaec` [LIBAEC], [CCSDS-121]; frame-size arithmetic
   against the `payload.yaml` comment (100.7 MB).

**Chapters.** 1, 2, 3, 5, 6, 7, 8, 9, 11, 13, 14; validation cases in Appendix C.

### 2.2 `tools/ccsds123_lab/` — teaching implementation of CCSDS 123 (optional)

**Purpose.** A readable, pure-Python implementation of the CCSDS 123.0-B-2 predictor and
sample-adaptive coder (lossless and near-lossless), so that students can see where the compression
ratio of a multispectral ocean scene comes from and what an error limit does to the image. Speed is
not a goal.

**Inputs.** A 3-D integer array (bands × lines × pixels) as `.npy` or a HawkEye Level-1 subset; a YAML
parameter set (prediction mode, number of bands for prediction, local sum type, error limits, coder
type).

**Method.** Follow the Blue Book's predictor and coder clauses [CCSDS-123]; report bits per sample,
ratio, maximum absolute error and PSNR; write the CCSDS 123 header so that an independent decoder can
read the stream.

**Validation benchmarks.** Lossless round trip (bit-exact); bit-exact agreement with an independent
open implementation on the same input and parameters (candidate implementations to be identified and
verified, open question Q7); qualitative agreement with the parameter-tuning trends of [BLANES2019].

**Chapters.** 11, problems in 9 and 11. If the editor prefers, Chapter 11 can rely on published
results and `libaec` alone and this tool is dropped.

## 3. Tools P1 expects other volumes to own

| Need | Expected owner | P1 use |
|---|---|---|
| Pointing/jitter PSD from reaction-wheel disturbances | S4 *Attitude Determination and Control* | Jitter MTF in Ch. 7 (P1 supplies the allocation, S4 the prediction) |
| Lumped-parameter thermal model of the FPA and lens barrel | S2 *Spacecraft Thermal Control* | Focus stability and dark signal in Ch. 12 |
| Modal analysis of the instrument mount | S1 *Spacecraft Structures* | First mode and launch-load interface in Ch. 12 |
| Radiation dose and NIEL at 513 km | D3 *Space Environment* | Detector degradation in Ch. 5 |
| Link and contact capacity | S8 / O2 | Data-volume closure in Ch. 11 |

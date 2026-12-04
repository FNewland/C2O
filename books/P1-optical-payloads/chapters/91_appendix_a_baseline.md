# Appendix A — The EOSAT-1 imager baseline

This appendix collects, in one place, every value that defines EOSAT-1's imager in this book: the values read from the simulator configuration, the series-wide values from the editor's baseline, the extensions the book adds, the analysis assumptions it makes, and the inconsistencies it found. Values computed from these inputs are kept in the number logs (`NUMBERS.md`, H1–H6, and `analysis/NUMBERS_chNN.md`).

## A.1 Values read from the configuration

Table A.1 lists them with their source files.

**Table A.1** — Configuration values used by this book (`sim/configs/eosat1/`, working tree of 1 December 2026).

| Quantity | Value | Source |
|---|---|---|
| Pixels across track (per band) | 8192 | `subsystems/payload.yaml: pixels_across_track` |
| Pixel pitch | 5.5 µm | `payload.yaml: pixel_pitch_um` |
| Effective focal length | 84.5 mm | `payload.yaml: focal_length_mm` |
| ADC depth | 12 bit | `payload.yaml: bits_per_pixel` |
| Line rate | 244 Hz (sized at the retired 450 km altitude) | `payload.yaml: line_rate_hz` |
| Raw data rate | 96 Mbit/s | `payload.yaml: data_rate_mbps` |
| Courseware image size | 4.0 MB (treated as MiB in the downlink) | `payload.yaml: image_size_mb` |
| Payload store | 20 000 MB, 8 segments | `payload.yaml: total_storage_mb, num_memory_segments` |
| Bands | 443, 560, 665, 865 nm | `mission.yaml: payload.bands` |
| Band widths | 20, 35, 30, 40 nm (manual); 20, 20, 20, 40 nm (model) | `manual/06_payload.md` §2.1; `payload_basic.py` |
| Planner field of view; roll limit | 29.856°; 14.928° | `planning/planner.yaml: imaging` |
| Planner solar-elevation gate | 10° | `planner.yaml: default_min_solar_elevation_deg` |
| Imaging activity booking; cooler lead | 660 s; 480 s | `planning/activity_types.yaml: imaging_pass` |
| Default capture; default integration time | 2048 lines; 2.0 ms per band | manual 06, commandable settings |
| Imager power, imaging / standby | 5.5 W / 2.4 W | `subsystems/eps.yaml` |
| Cooler input | 15 W | `payload.yaml`, `tcs.yaml: fpa_cooler_power_w` |
| Cooler technology (hardware) | thermoelectric, single stage (since 2026-12-04; closes L1-DR-10) | `payload.yaml: fpa_cooler_type` |
| Cooler Carnot fraction; imaging load; maximum lift | 0.23; 2.0 W; 40 K | `tcs.yaml` |
| FPA zone heat capacity and time constant | 100 J/K; 120 s (UA = 0.833 W/K) | `tcs.yaml: zones` |
| FPA setpoint; command range | −15 °C; −20 to 0 °C | `tcs.yaml: fpa_envelope` |
| Regulation (3σ); uncooled maximum | 0.5 K; +12.5 °C | `tcs.yaml: fpa_envelope` |
| Chain offsets: cold finger, die | −0.5 K below bracket; +0.5 K above finger | `tcs.yaml: fpa_envelope` |
| Readiness | −1/+5 K of the active setpoint and ≤ −3 °C, 60 s hysteresis | `tcs.yaml`, manual 06 §3.1 |
| FPA limits (cold finger) | yellow −22.5/+13.5 °C; red −26.0/+17.0 °C | manual 06 §6, `mcs/limits.yaml` |
| Imager mass; thermal couplings | 1.1 kg; 1.5 W/K to −Z radiator, 0.02 W/K to frame | `tcs.yaml: network` |
| Imaging limits | 30 min per orbit (thermal); 77 % duty (power); 10 min continuous; SoC ≥ 40 % | manual 06 §3.2, §8 |
| Capture gate | AOCS FINE_POINT, total pointing error < 0.05° | `payload_basic.py`; COM-012 |
| FINE_POINT pointing error (1σ) | 0.007° | `subsystems/aocs.yaml` |
| Orbit | 513 km mean altitude, 97.39°, 15.24 rev/day, R_E 6371 km | `orbit.yaml` |
| HIGH downlink rung | 128 kbit/s | `subsystems/ttc.yaml: tm_rate_tiers` |
| Calibration duration | 30 s for a dark-and-flat run, 15 s per phase | `payload_basic.py: calibration_duration_s` |
| Decontamination target (default) | +50 °C | `commands/tc_catalog.yaml: TCS_DECONTAMINATION_START` |

## A.2 Series-wide values

From the editor's register [EOSAT1_SERIES_BASELINE]: design life 3 years; SpaceX Transporter-class rideshare in an EXOpod Nova 6UXL slot; random MPE 5.57 grms and protoflight 8.19 grms; quasi-static design loads 10 g axial and 17 g lateral; protoflight model with an engineering model for the avionics. This book uses the launch environment in Chapters 12 and 13 through the C2O tool `testlevels`, and the model philosophy in Chapter 13.

## A.3 Extensions and assumptions

The configuration does not define the instrument's aperture, optical form, detector noise, transmittance, image-quality budget or calibration plan. The book adds them as extensions (hardware or design properties proposed for EOSAT-1) and assumptions (analysis allocations that stay inside the volume). The pass-0 set X-01 to X-09 and A-01, A-02 is in `EOSAT1_EXTENSIONS.md`; the chapters refined it and proposed additions, which Table A.2 gathers under final identifiers for the editor to merge.

**Table A.2** — Extensions and assumptions of this edition. "Refines" entries change no identifier.

| ID | Item | Value | Chapter |
|---|---|---|---|
| X-01 | Optical form | Refractive, about ten elements in two groups, image-space near-telecentric, radiation-tolerant glasses | 3 |
| X-01 (refines) | Paraxial layout | Groups f₁ = 120 mm, f₂ = 60 mm, 94.79 mm apart; stop 34.79 mm behind group 1; entrance pupil 49.0 mm behind group 1; back focal distance 17.75 mm; track 112.5 mm; clear apertures 56.3 / 51.4 mm | 3 |
| X-01 (refines) | Chief-ray angle at the focal plane | ≤ 5° over the field | 3, 8 |
| X-01 (refines) | Wavefront-error budget | ≤ 60 nm rms total (design 30, fabrication 35, alignment 30, environment 25 nm) | 4 |
| X-01 (refines) | Colour correction | Apochromatic over 443–865 nm (P1-DR-04) | 4 |
| X-01 (refines) | Athermalisation | Lens–barrel residual thermal focal coefficient ≤ 4.66 ppm/K (P1-DR-16); titanium barrel as Chapter 4's choice, subject to that requirement | 4, 12 |
| X-02 | Working f-number and aperture | N = 2.8, D = 30.2 mm; lower bound N ≥ 2.65 from PLR-06 at 4.098 ms | 3 |
| X-03 | Detector architecture | One die, four parallel 8192 × 5.5 µm lines with bonded strip filters | 5, 8 |
| X-03 (refines) | Line spacing; filter gap; dead zone; band order | 165.0 µm (30 px); 0.30 mm; 50 µm; 443, 560, 665, 865 nm along track | 8 |
| X-03 (refines) | 865 nm filter blocking, 400–700 nm | average transmittance ≤ 1.3 × 10⁻⁴ | 8 |
| X-04 | Detector parameters | QE 0.45 / 0.60 / 0.58 / 0.30; read noise 25 e⁻; full well 40 000 e⁻; dark 200 e⁻/s at −15 °C | 5 |
| X-05 | Transmittance (lens × filter) | 0.65 / 0.72 / 0.72 / 0.70 | 6 |
| X-06 | Band widths (reconciliation) | 20 / 35 / 30 / 40 nm from the manual (see P1-DR-07) | 8 |
| X-07 | Nominal integration time | 4.098 ms (full configured line period); the 2.0 ms command default is a reduced-dwell setting | 6 |
| X-08 | Dynamic-range policy | Linear to full well at Ltyp-class radiances (21–45 % fill in the visible, 5 % at 865 nm); saturation above 3.5 / 2.2 / 4.8 / 19.6 × Ltyp at 4.098 ms; no band saturates below IOCCG Lhigh; all saturate at Lmax (corrected wording, Chapter 6) | 6 |
| X-09 | On-board calibration set | Shutter darks, lamp flat field, filter wheel as ND/closed, no diffuser, monthly lunar views | 10 |
| X-09 (refines) | Calibration calendar; lunar scan profile; commissioning linearity set; dark acceptance criterion | daily darks, weekly lamp, monthly lunar at fixed phase; 0.1–0.91 °/s scan (S4 interface, P1-DR-11); 0.35 / 0.7 / 1.4 ms (P1-DR-12); temporal noise within 20 % of pre-flight (P1-DR-10) | 10 |
| X-10 | Definition of the 4 MiB courseware image (Q6) | A four-band 300 m aggregate, 910 px × 576 lines of 16-bit samples (150 × 273 km); alternative an 836 × 836 px full-resolution crop | 11 |
| X-11 | Default compression | CCSDS 123 near-lossless, absolute error limit 1 DN (ratio about 2.8 over ocean) (P1-DR-14) | 11 |
| X-12 | Payload data interface | SpaceWire at ≥ 120 Mbit/s for packed 12-bit samples | 11 |
| X-13 | Physical cold-stage parasitic conductance (design value) | 0.05 W/K (bottom-up 2.28 × 10⁻³ W/K) (P1-DR-15) | 12 |
| X-14 | Instrument mount | First mode ≥ 300 Hz; design load 41.2 g (3σ) per axis; foot-to-foot ΔT ≤ 2.8 K (Al) / 7.6 K (Ti) | 12 |
| X-15 | External baffle | 53.6 mm, aperture 84.9 mm (Sun exclusion 52.81°) on a 56.3 mm front element | 12 |
| X-16 | Contamination allocation | ≤ 2 % transmittance loss at 443 nm at end of life over two sensitive surfaces; RML < 1.0 %, CVCM < 0.10 % | 12 |
| A-01 | Residual aberration and fabrication MTF factor at Nyquist | 0.75 (retained, now backed by the Chapter 4 budget) | 4, 7 |
| A-02 | Line-of-sight jitter within one dwell | 0.10 px rms (6.51 µrad) | 7 |
| A-03 | Orbit position knowledge for geolocation | 10 m (1σ) | 2, 14 |
| A-04 | Line time-tag error | 1 ms (1σ), GPS-disciplined | 2, 14 |
| A-05 | Image-product packetisation | 1024-octet data field, CFDP as in Chapter 11: 3.00 % overhead | 11 |

*[Source: `EOSAT1_EXTENSIONS.md`; `analysis/EXTENSIONS_ch02.md` … `EXTENSIONS_ch12.md`. Provisional identifiers in the chapter files: Chapter 11's X-10 to X-12 and A-11 are kept as X-10 to X-12 and A-05; Chapter 12's X-12a to X-12d become X-13 to X-16.]*

Chapter-level analysis assumptions that are not proposed for EOSAT-1 (for example the doubling temperature of 7 K, the lens focal coefficient of the Chapter 4 singlet, a Q of 10 for the mount, the bench noise of the through-focus scan, the synthetic ocean texture) are stated where used and listed in the corresponding `NUMBERS_chNN.md`.

## A.4 Inconsistencies found in the configuration

Table A.3 lists each one with the way this book treats it.

**Table A.3** — Inconsistencies between the configuration, the manual, the model and physics. "Finding" refers to Appendix F.

| # | Inconsistency | Where | Treatment in this book |
|---|---|---|---|
| 1 | Raw data rate ~40 Mbit/s (manual) against 96 Mbit/s (`payload.yaml`); 95.9 Mbit/s at 244 Hz, 82.9 Mbit/s at the matched rate | manual 06 §2; `payload.yaml` | Uses 95.9 Mbit/s (Ch. 11); documentation correction |
| 2 | Compression 6:1–8:1 over ocean (manual) and 3.5 (model) against lossless capability of about 2 | manual 06 §2.3; `payload_basic.py` | P1-DR-14 |
| 3 | Band widths 20/35/30/40 nm (manual) against 20/20/20/40 nm (model) | manual 06 §2.1; `payload_basic.py` | P1-DR-07; X-06 |
| 4 | 244 Hz line rate sized at 450 km oversamples by 1.157 at 513 km | `payload.yaml` | Open question Q5; X-07 |
| 5 | Downlink time of a 100.7 MB frame "~4.4 h" predates the 128 kbit/s rung (2.18 h) | `payload.yaml` comment | Documentation correction |
| 6 | SNR parameter labelled "(dB)" with values that read as linear ratios | `payload_basic.py` | Documentation correction |
| 7 | Reference part: 1.1 kg and 5.5/2.4 W configured against 1.26 kg and 6.75/2.75 W on the current product page | `eps.yaml`, `tcs.yaml`; [SIMERA-TS100] | Configured values used; S1 records the mass question |
| 8 | 12.40 kg wet mass against the CDS 12.00 kg for 6U | `prop.yaml`; [CDS-R14.1] | Series baseline item, owned by V2 |
| 9 | Attitude-quality table grades blur by absolute attitude error | manual 06 §2.4 | P1-DR-06 |
| 10 | Imaging attitude constraint 0.5° (manual) against the 0.05° capture gate (model) | manual 06 §3.2, §7.1; `payload_basic.py` | P1-DR-17 |
| 11 | COM-011 dark limits do not test the detector; COM-011 linearity set saturates over desert sites | COM-011 | P1-DR-10, P1-DR-12 |
| 12 | The FPA zone's lumped parasitic conductance (0.833 W/K) sets the 15 W cooler and its Stirling classification | `tcs.yaml` | P1-DR-15 (teaching abstraction) |
| 13 | Swath of 273 km at 513 km against the 240 km ruling made at 450 km | `payload.yaml`; `planner.yaml` | Open question Q1; configured geometry used |

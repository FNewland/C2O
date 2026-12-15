# P1 Optical Payloads — Numbers

Every computed or assumed number in the volume, with its script, inputs and independent check.
Pass 0 (planning, 2026-12-01) records the six headline numbers from `analysis/00_baseline_check.py`
(run 2026-12-01; full output in `analysis/00_baseline_check.out`, machine-readable in
`analysis/00_baseline_check.json`). Inputs are read from `sim/configs/eosat1/` at the working-tree
state of 2026-12-01; extensions are from `EOSAT1_EXTENSIONS.md`.

Label key: **C** calculated from config values; **E** depends on an EXTENSION; **A** depends on an
ASSUMPTION.

## Inputs read from the configuration

| Quantity | Value | Source |
|---|---|---|
| Pixels across track | 8192 | `subsystems/payload.yaml: pixels_across_track` |
| Pixel pitch | 5.5 µm | `payload.yaml: pixel_pitch_um` |
| Focal length | 84.5 mm | `payload.yaml: focal_length_mm` |
| ADC depth | 12 bit | `payload.yaml: bits_per_pixel` |
| Line rate (configured) | 244 Hz | `payload.yaml: line_rate_hz` |
| Raw data rate (configured) | 96 Mbit/s | `payload.yaml: data_rate_mbps` |
| Courseware image size | 4.0 MB (treated as MiB by ttc/O1) | `payload.yaml: image_size_mb` |
| Bands | 443, 560, 665, 865 nm | `mission.yaml: payload.bands` |
| Band widths | 20, 35, 30, 40 nm | `manual/06_payload.md` §2.1 |
| Mean altitude | 513 km | `orbit.yaml: altitude_km` |
| Inclination | 97.39° | `orbit.yaml: inclination_deg` |
| Earth radius (mean) | 6371.0 km | `orbit.yaml: earth_radius_km` |
| Mean motion | 15.24 rev/day | `orbit.yaml: tle_line2` |
| FINE_POINT pointing error (1σ) | 0.007° | `subsystems/aocs.yaml: control.modes.FINE_POINT.pointing_sigma_deg` |
| HIGH downlink rung | 128 000 bit/s | `subsystems/ttc.yaml: tm_rate_tiers` |
| Planner FOV | 29.856° | `planning/planner.yaml: imaging.fov_deg` |
| Default capture length | 2048 lines | `PAYLOAD_CAPTURE` default (manual 06, commandable settings) |
| Default integration time | 2.0 ms | `PAYLOAD_SET_INTEGRATION_TIME` default (manual 06) |

External inputs: IOCCG-13 Table 4.1 Ltyp = 70.2 / 33.9 / 16.0 / 4.5 W m⁻² µm⁻¹ sr⁻¹ and
SNR-spec 1000 / 1000 / 1000 / 600 at 1 km for 443 / 555 / 665 / 865 nm (EOSAT-1's 560 nm band uses the
555 nm entry); Lmax = 664 / 643 / 536 / 333. Constants: GM = 398 600.4418 km³ s⁻², h and c exact SI.

## H1 — GSD and swath at 513 km (C)

| Quantity | Value | Unit |
|---|---|---|
| IFOV p/f | 65.09 | µrad |
| GSD at nadir, h·p/f | 33.39 | m |
| Full FOV 2·atan(N p / 2f) | 29.856 | deg |
| Swath, flat Earth 2h·tan(FOV/2) | 273.5 | km |
| Swath, spherical Earth | 274.3 | km |
| Cross-track GSD at swath edge | 36.1 | m |

**Checks.** (1) Spherical-Earth geometry (law of sines in the Earth-centre/satellite/target triangle)
gives 274.3 km against 273.5 km flat; the 0.3 % difference is the expected small curvature correction
at a 15° half-angle. (2) The computed FOV equals `planner.yaml` and `geometry.yaml` (29.856°).
(3) GSD and swath agree with the manual's quoted ~33.4 m and ~273 km (06 §2). (4) Dimensional:
m × m / m = m.

## H2 — Line rate, dwell, data rate and frame size (C)

| Quantity | Value | Unit |
|---|---|---|
| Circular orbital speed √(GM/r) | 7.6094 | km/s |
| Sub-satellite speed (non-rotating Earth) | 7.0423 | km/s |
| Velocity-matched line rate v_g/GSD | 210.9 | Hz |
| Dwell (matched line period) | 4.741 | ms |
| Configured line period (1/244 Hz) | 4.098 | ms |
| Along-track oversampling 244/210.9 | 1.157 | — |
| Along-track sample spacing at 244 Hz | 28.9 | m |
| Raw rate at matched line rate | 82.9 | Mbit/s |
| Raw rate at 244 Hz | 95.9 | Mbit/s |
| Raw frame, 2048 lines × 8192 px × 4 bands × 12 bit | 100.66 | MB |
| Raw frame / 4 MiB courseware image | 24.0 | — |
| Strip length, 2048 lines at 244 Hz | 59.1 | km |
| Downlink time of one raw frame at 128 kbit/s × 0.8 | 7864 (2.18 h) | s |
| Downlink time of the 4 MiB courseware image | 327.7 | s |
| Ground speed with Earth rotation, equator | 7.1170 | km/s |

**Checks.** (1) Recomputing the config's 95.9 Mbit/s from its own 244 Hz reproduces
`data_rate_mbps: 96`. (2) The 100.66 MB frame equals the 100.7 MB stated in the `payload.yaml`
comment. (3) The 327.7 s dump equals O1's printed value (O1 Ch. 8) and NUMBER_LOG's 262.1 s divided
by 0.8. (4) Earth rotation changes the ground speed by 1.1 % at the equator, so the non-rotating value
is adequate for line-rate sizing; Chapter 2 shows the latitude dependence.

## H3 — SNR at the IOCCG typical radiance (E, A)

Inputs: N = 2.8 (D = 30.2 mm) [X-02]; τ and QE [X-04, X-05]; read noise 25 e⁻, full well 40 000 e⁻,
dark 200 e⁻/s [X-04]; t_int = 4.098 ms [X-07]. Aggregation assumes uncorrelated noise:
SNR_agg = SNR·√n with n = (300/33.39)² = 81 and (1000/33.39)² = 897 pixels.

| Band | Signal at Ltyp (e⁻) | SNR full res | SNR at 2.0 ms | SNR 300 m | SNR 1 km | IOCCG spec (1 km) | NEΔL full res (W m⁻² µm⁻¹ sr⁻¹) | Lmax / full well |
|---|---|---|---|---|---|---|---|---|
| 443 | 11 374 | 103.8 | 70.6 | 933 | 3109 | 1000 | 0.676 | 2.69 |
| 560 | 17 946 | 131.7 | 90.4 | 1183 | 3943 | 1000 | 0.257 | 8.51 |
| 665 | 8 334 | 88.0 | 59.3 | 791 | 2636 | 1000 | 0.182 | 6.98 |
| 865 | 2 044 | 39.5 | 24.7 | 355 | 1183 | 600 | 0.114 | 3.78 |

**Checks.** (1) Second route: image-plane irradiance with the exact cone factor πLτ/(1+4N²) gives
0.9691 × the etendue route in every band, equal to 4N²/(1+4N²) at N = 2.8, so the two routes agree
to the expected paraxial factor. (2) Hand calculation for 443 nm: LΔλ = 1.404 W m⁻² sr⁻¹;
× π/(4N²) × τ × p² × t × λ/(hc) × QE = 11 375 e⁻ (script 11 374). (3) Limiting case: with read
noise and dark set to zero the SNR tends to √S (106.7 at 443 nm); the computed 103.8 sits just below
it, and at 865 nm (39.5 against 45.2) read noise matters, as expected for the weakest band.
(4) Order of magnitude: the simulator's `snr_nominal` values are 40–50 per band
(`payload_basic.py` `_BANDS`), the same order as these full-resolution values. (5) The 1 km
aggregates exceed the IOCCG-13 SNR-spec in all four bands while the full-resolution values do not;
this is the expected behaviour of a 33 m instrument measured against a 1 km specification and is a
teaching point of Ch. 6 and 9, not an error.

**Finding to carry.** At the nominal dwell the detector saturates at IOCCG Lmax in every band
(2.7–8.5 × full well). Open question Q3.

## H4 — MTF at the detector Nyquist frequency (E, A)

Nyquist = 1/(2p) = 90.91 cycles/mm. Detector (square pixel, 100 % fill) 0.637. Along-track smear for
t_int = 4.098 ms at the matched rate: 0.864 px → 0.720. Jitter 0.10 px rms [A-02] → 0.952. Aberration
and fabrication factor 0.75 [A-01].

| Band | Diffraction MTF (closed form) | Diffraction MTF (numerical pupil autocorrelation) | Q = λN/p | Airy diameter (µm) | Depth of focus ±2λN² (µm) | System MTF across track | System MTF along track |
|---|---|---|---|---|---|---|---|
| 443 | 0.8567 | 0.8568 | 0.23 | 3.03 | ±6.9 | 0.389 | 0.280 |
| 560 | 0.8191 | 0.8192 | 0.29 | 3.83 | ±8.8 | 0.372 | 0.268 |
| 665 | 0.7855 | 0.7855 | 0.34 | 4.54 | ±10.4 | 0.357 | 0.257 |
| 865 | 0.7219 | 0.7220 | 0.44 | 5.91 | ±13.6 | 0.328 | 0.236 |

**Checks.** (1) The diffraction MTF from the closed form agrees with a 1024 × 1024 numerical
autocorrelation of a circular pupil to 1 × 10⁻⁴. (2) Limiting cases: detector MTF at Nyquist equals
2/π; smear MTF tends to 1 as t_int → 0. (3) Q < 0.5 in all bands means the optics pass more spatial
frequency than the detector samples, so the system is detector-limited; consistent with diffraction
MTF ≥ 0.72. (4) The along-track system MTF is lower than across-track because of smear; the
difference is the reason pushbroom instruments with long dwells oversample along track or use TDI
(Ch. 5, 7).

## H5 — Equatorial revisit of the nadir swath, daylight passes (C)

| Quantity | Value | Unit |
|---|---|---|
| Ground-track angle at the ascending node (rotating Earth) | 101.09 | deg |
| Longitude span covered on the equator per pass | 279.6 | km |
| Fraction of the equator covered per day (15.24 day passes) | 0.1064 | — |
| Mean revisit, coverage-fraction estimate | 9.40 | days |
| Ground-track repeat cycle (15.24 × 25 = 381 rev) | 25 | days |
| Mean revisit, ground-track simulation (1/visit rate, 720 targets, 50 days) | 9.39 | days |
| Median gap between visits (simulation) | 4.00 | days |
| Longest gap (simulation) | 21.0 | days |

**Checks.** (1) The analytic coverage-fraction estimate (9.40 d) and the simulation's mean (9.39 d)
agree to 0.1 %. (2) The minimum and median gap of 4 days is the sub-cycle of the 381/25 repeat, and
the 21-day maximum is the complementary gap within the 25-day cycle (4 + 21 = 25). (3) Only nadir
imaging is counted, consistent with `planner.yaml: max_off_nadir_deg = 14.928` (half the FOV, no roll
for imaging). Revisit improves with latitude; Ch. 2 extends the simulation to all latitudes and adds
cloud statistics.

## H6 — Geolocation error from pointing (C)

| Quantity | Value | Unit |
|---|---|---|
| IFOV | 0.00373 | deg |
| FINE_POINT error 0.007° in IFOV | 1.88 | IFOV |
| Ground displacement h·tan(0.007°) | 62.7 | m |
| Same in GSD | 1.88 | GSD |
| Ground displacement for 0.1° (manual "full quality" threshold) | 895 | m |

**Checks.** (1) Small-angle and exact-tangent results agree to 0.1 m. (2) 62.7 m / 33.39 m = 1.88,
the same ratio as 0.007° / IFOV, as it must be. **Finding.** The manual's attitude-quality table
(06 §2.4) calls < 0.1° "full quality", but 0.1° moves the image by 895 m, about 27 GSD; the table
mixes pointing (geolocation) with stability (blur). Ch. 7 separates the two using ECSS-E-ST-60-10
error indices.

## Auxiliary values

| Quantity | Value | Unit | Basis |
|---|---|---|---|
| Aperture diameter f/N | 30.2 | mm | script H3 |
| Quantisation step, 40 000 e⁻ / 4096 DN | 9.77 | e⁻/DN | X-04 with 12-bit ADC |
| Pixels in 300 m / 1 km aggregate | 81 / 897 | — | script H3 |

## Configuration discrepancies found (for the editor; P1 does not change `sim/`)

1. **Raw data rate.** `manual/06_payload.md` §2 says ~40 Mbit/s raw and 5–20 Mbit/s compressed;
   `payload.yaml` says 96 Mbit/s; the velocity-matched rate at 513 km is 82.9 Mbit/s (H2).
2. **Compression ratio.** Manual §2 and §2.3: 2:1 to 8:1 by scene; `payload.yaml` comment: CCSDS-123
   ratio 1.5–4.0; `PAYLOAD_SET_COMPRESSION` ratio override range 0–4.0. Lossless CCSDS-123 on 12-bit
   multispectral data is typically near the lower range; 6:1–8:1 implies near-lossless or lossy coding.
   P1 will state the ratio as an analysed result in Ch. 11.
3. **Band widths.** Manual 20/35/30/40 nm; `payload_basic.py` 20/20/20/40 nm (X-06).
4. **Line rate.** 244 Hz was sized at the retired 450 km; at 513 km it oversamples along track by
   1.157 (28.9 m × 33.4 m samples). The owner decision flagged in `payload.yaml` is still open.
5. **Downlink time in a comment.** `payload.yaml` says a 100.7 MB frame needs "~4.4 h of effective
   contact"; at the current 128 kbit/s HIGH rung with the 0.8 allowance it is 2.18 h (H2). The comment
   predates the rate ladder.
6. **SNR units in the model.** `payload_basic.py` labels `snr` "(dB)" with a default of 45; the band
   table's `snr_nominal` values of 40–50 read as linear ratios. 45 dB would be a linear 178.
7. **Reference part.** The Simera Sense TriScape100 page now lists 1.26 kg and 6.75 W imaging /
   2.75 W idle; `eps.yaml`/`tcs.yaml` carry 1.1 kg and 5.5 / 2.4 W from a datasheet via satnow.com.
8. **6U mass limit (outside P1's scope).** CDS Rev. 14.1 lists 12.00 kg for 6U; EOSAT-1 is 12.40 kg wet.
   Passed to V2 (launch interfaces) and the editor.
9. **Attitude-quality table.** See H6.


---

# Chapter number logs (merged at review, 2026-12-03)


The per-chapter logs `analysis/NUMBERS_ch01.md` … `NUMBERS_ch14.md` are appended below unchanged in content, by chapter, with their headings demoted one level and finding identifiers converted to the final P1-DR numbers of Appendix F. The per-chapter files stay in `analysis/`. All 47 analysis scripts were rerun from a clean shell on 2026-12-03 and reproduced every JSON output byte for byte (REVIEW.md §1).


## Chapter 1 (from `analysis/NUMBERS_ch01.md`)

## P1 Chapter 1 — Numbers (requirements, comparators, flow-down)

Every computed number quoted in Chapter 1, produced by the scripts named below (run 2026-12-01,
working tree of that date; outputs in the `.out` and `.json` files beside each script). Each table is the
script's own printed output, pasted unchanged. Labels: **C** calculated from config values; **E** depends on
an EXTENSION in `EOSAT1_EXTENSIONS.md`; **A** depends on an ASSUMPTION stated below. The editor merges this
file into `NUMBERS.md`.

### Script `ch01_requirements.py` (C, E)

Inputs: `payload.yaml` (8192 px, 5.5 µm, 84.5 mm, 12 bit, 244 Hz), `orbit.yaml` (513 km, Re 6371 km),
`eps.yaml` (5.5 / 2.4 / 15.0 W), `aocs.yaml` (FINE_POINT 0.007°), A-02 (0.1 px jitter), X-02 (N = 2.8);
comparator figures from SOURCES keys HAWKEYE (120 m, 200 km scene width), KNIGHT2014 (30 m, 185 km,
14 × 494 detectors), GASCON2017 (10 m, 295 km), SIMERA-TS100 (4.75 m, 19.4 km, 580 mm, 95 mm, 4096 px),
PLANET-SPECS (Dove Classic 3.0–4.1 m, 24 km; SuperDove 3.7–4.2 m, 32.5 km). SpaceCDF functions are called
directly from `design/packages/spacecdf-common`.

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| IFOV p/f | 65.09 | urad | payload.yaml | dimension m/m |
| Nadir GSD | 33.39 | m | 513 km, 5.5 um, 84.5 mm | manual 06 Sec. 2: ~33.4 m |
| Full FOV | 29.856 | deg | 8192 x 5.5 um, 84.5 mm | = planner.yaml fov_deg |
| Swath, flat Earth 2h tan(FOV/2) | 273.5 | km |  | = N*GSD exactly (see WE 1.2) |
| Swath, spherical Earth | 274.3 | km | Re = 6371 km | 0.3 % above flat; NUMBERS H1 |
| Pixels per side of a 300 m cell | 8.98 | px | GSD 33.39 m | integer block 9 x 9 = 81 |
| Pixels in a 300 m cell | 81 | px |  | sqrt gain 8.98 |
| Pixels per side of a 1000 m cell | 29.95 | px | GSD 33.39 m | integer block 30 x 30 = 900 |
| Pixels in a 1000 m cell | 897 | px |  | sqrt gain 29.95 |
| SpaceCDF native_gsd_m | 33.39 | m | payload_sizing.native_gsd_m(513,5.5,84.5) | equals h p / f |
| SpaceCDF camera_geometry swath | 273.5 | km | rounded by the function | N*GSD |
| N x GSD | 273.535 | km |  | flat formula 273.535 km: identical |
| Spherical minus flat swath | 0.81 | km |  | 0.30 % |
| EOSAT-1 (this book): implied pixels across | 8192 | px | 273.5352426035503 km / 33.4 m [config] | pushbroom |
| HawkEye (SeaHawk, 3U): implied pixels across | 1667 | px | 200 km / 120 m [HAWKEYE] | scene width 200 km at ~575 km |
| Landsat 8 OLI: implied pixels across | 6167 | px | 185 km / 30 m [KNIGHT2014] | pushbroom, 14 FPMs |
| Sentinel-2A MSI (VNIR 10 m): implied pixels across | 29500 | px | 295 km / 10 m [GASCON2017] | compound swath, 786 km |
| TriScape100: implied pixels across | 4084 | px | 19.4 km / 4.75 m [SIMERA-TS100] | frame, at 500 km |
| Dove Classic (PS2): implied pixels across | 6761 | px | 24.0 km / 3.55 m [PLANET-SPECS] | frame 24 x 8 km |
| SuperDove (PSB.SD): implied pixels across | 8228 | px | 32.5 km / 3.95 m [PLANET-SPECS] | frame 32.5 x 19.6 km |
| TriScape100 implied vs actual 4096 px | 4084 | px | 19.4 km/4.75 m | actual 4096: 0.3 % (rounding) |
| OLI detectors per MS band (14 x 494) | 6916 |  | KNIGHT2014 | > 6167 implied: FPM overlap |
| TriScape100 across-track FOV from optics | 2.23 | deg | 4096 x 5.5 um, 580 mm | page: 2.22 deg |
| TriScape100 GSD from optics at 500 km | 4.74 | m |  | page: 4.75 m |
| TriScape100 f-number f/D | 6.1 |  | 580/95 mm |  |
| Jitter allocation 0.1 px | 6.51 | urad rms | A-02 x IFOV | = 1.34 arcsec |
| Pointing knowledge for 1 GSD geolocation at nadir | 0.00373 | deg | IFOV | = 13.4 arcsec |
| Pointing knowledge for 1 km geolocation at nadir | 0.112 | deg | atan(1/513) | small angle agrees |
| Raw rate at 244 Hz | 95.9 | Mbit/s | 8192 x 4 x 12 x 244 | payload.yaml 96 |
| Raw rate at matched 210.9 Hz | 82.9 | Mbit/s |  | NUMBERS H2 |
| Payload power while imaging (imager + cooler) | 20.5 | W | eps.yaml 5.5 + 15.0 |  |
| Payload standby power | 2.4 | W | eps.yaml |  |
| Cooler share of imaging power | 73 | % |  |  |
| Raw data per minute of imaging | 720 | MB | 95.9 Mbit/s |  |
| Raw data in 10 min of imaging | 7.20 | GB |  | vs 20 GB store (payload.yaml) |
| Contact time to dump a 10-min raw strip at HIGH | 7 | days of contact | 128 kbit/s x 0.8 | order-of-magnitude gap |
| FINE_POINT 0.007 deg in IFOV | 1.88 | IFOV | aocs.yaml | NUMBERS H6 |
| P4: pixels for 10 m over 273.5 km | 27354 | px |  |  |
| P4: focal-plane length | 150.4 | mm | 5.5 um |  |
| P4: focal length | 282.2 | mm |  |  |
| P4: aperture at N = 2.8 | 100.8 | mm |  | vs 98.3 mm envelope width |
| P4: raw rate at matched line rate | 925 | Mbit/s |  |  |
| P5: body-rate error for 0.1 px smear in 4.098 ms | 0.0910 | deg/s |  | 1.59 mrad/s |
| P3: EOSAT-1 (this book) pixels per 300 m cell | 80.72 | px |  |  |
| P3: HawkEye (SeaHawk, 3U) pixels per 300 m cell | 6.25 | px |  |  |
| P3: Landsat 8 OLI pixels per 300 m cell | 100.00 | px |  |  |
| P3: Sentinel-2A MSI (VNIR 10 m) pixels per 300 m cell | 900.00 | px |  |  |
| P3: TriScape100 pixels per 300 m cell | 3988.92 | px |  |  |
| P3: Dove Classic (PS2) pixels per 300 m cell | 7141.44 | px |  |  |
| P3: SuperDove (PSB.SD) pixels per 300 m cell | 5768.31 | px |  |  |

size_optical_imager f/8: {'aperture_mm': 10.5625, 'focal_mm': 84.5, 'swath_km': 280.20568363209986, 'data_rate_mbps': 1920.0, 'mass_kg': 2.0217110125605937, 'power_w': 6.065133037681781}

### Independent checks

1. N × GSD equals the flat-Earth swath 2h·tan(atan(Np/2f)) to the last digit (273.535 km), because
   tan(atan x) = x; the spherical swath (274.3 km) agrees with NUMBERS.md H1 by a separate law-of-sines route.
2. TriScape100: GSD and FOV recomputed from the published optics (4.74 m, 2.23°) agree with the published
   4.75 m and 2.22° to rounding; implied pixels across (4084) agree with the 4096 px sensor to 0.3 %.
3. OLI: 14 × 494 = 6916 detectors per band exceeds the 6167 implied by 185 km / 30 m, consistent with the
   overlapping FPMs described in KNIGHT2014.
4. Raw rate at 244 Hz reproduces `payload.yaml data_rate_mbps: 96`.
5. Dimensional: rate limit (rad/s) = px × rad/px ÷ s.

### SpaceCDF first-cut sizing (Ch. 1 WE 1.2 and Ch. 3 §3.1)

`size_optical_imager(gsd_m=33.39, altitude_km=513, pixel_size_um=5.5, swath_pixels=8192, f_number=8)`
returns aperture 10.56 mm, swath 280.2 km, data rate 1920 Mbit/s, mass 2.02 kg, power 6.07 W. The swath uses
the full angle Np/f inside tan(·/2) (overstates by 2.4 %), and the data rate assumes a fixed 40 MHz detector
read rate rather than the velocity-matched line rate (20× the 95.9 Mbit/s the configured line rate gives). Finding P1-DR-01.

### Assumptions

None beyond A-02 and X-02. The HawkEye 200 km figure is the published scene width, used as its swath.


## Chapter 2 (from `analysis/NUMBERS_ch02.md`)

## P1 Chapter 2 — Numbers (geometry, revisit, illumination, geolocation)

Every computed number quoted in Chapter 2, produced by the scripts named below (run 2026-12-01,
working tree of that date; outputs in the `.out` and `.json` files beside each script). Each table is the
script's own printed output, pasted unchanged. Labels: **C** calculated from config values; **E** depends on
an EXTENSION in `EOSAT1_EXTENSIONS.md`; **A** depends on an ASSUMPTION stated below. The editor merges this
file into `NUMBERS.md`.

### Script `ch02_geometry.py` (C, A)

Inputs: `payload.yaml`, `orbit.yaml` (513 km, 503–530 km range from its comment, 97.39°, 15.24 rev/day),
`aocs.yaml` (FINE_POINT 0.007°; star tracker NEA 6″/40″, LF bias 3″, misalignment 15″), `obdh.yaml`
(clock drift 12 ppm). GM 398 600.4418 km³ s⁻², sidereal day 86 164.0905 s.

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| 503 km: nadir GSD | 32.74 | m | h p/f | manual 06 Sec. 2.2 |
| 503 km: swath flat / spherical | 268.2 / 269.0 | km |  | manual: 268/273/283 (flat) |
| 503 km: edge GSD cross / along (spherical) | 35.4 / 34.0 | m |  | flat 35.1 / 33.9 |
| 503 km: edge slant range | 522.0 | km | law of sines | law of cosines 522.0 |
| 503 km: view zenith at edge | 16.14 | deg |  | > nadir angle 14.928 (curvature) |
| 513 km: nadir GSD | 33.39 | m | h p/f | manual 06 Sec. 2.2 |
| 513 km: swath flat / spherical | 273.5 / 274.3 | km |  | manual: 268/273/283 (flat) |
| 513 km: edge GSD cross / along (spherical) | 36.1 / 34.7 | m |  | flat 35.8 / 34.6 |
| 513 km: edge slant range | 532.4 | km | law of sines | law of cosines 532.4 |
| 513 km: view zenith at edge | 16.16 | deg |  | > nadir angle 14.928 (curvature) |
| 530 km: nadir GSD | 34.50 | m | h p/f | manual 06 Sec. 2.2 |
| 530 km: swath flat / spherical | 282.6 / 283.5 | km |  | manual: 268/273/283 (flat) |
| 530 km: edge GSD cross / along (spherical) | 37.3 / 35.8 | m |  | flat 36.9 / 35.7 |
| 530 km: edge slant range | 550.1 | km | law of sines | law of cosines 550.1 |
| 530 km: view zenith at edge | 16.20 | deg |  | > nadir angle 14.928 (curvature) |
| P1: 40 deg FOV edge GSD cross / along | 38.4 / 35.7 | m |  | flat cross 37.8 |
| P1: 40 deg FOV swath (spherical) | 375.5 | km |  |  |
| Ground speed (non-rotating) | 7.0423 | km/s | sqrt(mu/r) Re/r | NUMBERS H2 |
| Matched line rate | 210.9 | Hz |  |  |
| Oversampling at 244 Hz | 1.157 |  |  |  |
| Along-track sample spacing at 244 Hz | 28.9 | m |  |  |
| Image motion during one 4.098 ms line | 0.864 | px |  | = 1/oversampling |
| Matched line rate at 503 km | 215.6 | Hz |  |  |
| Matched line rate at 530 km | 203.4 | Hz |  |  |
| lat 0 deg: v_rel / crab / matched rate | 7.1170 / 3.71 / 213.1 | km/s / deg / Hz | ascending pass | speed change +1.06 % |
| lat 15 deg: v_rel / crab / matched rate | 7.1160 / 3.58 / 213.1 | km/s / deg / Hz | ascending pass | speed change +1.05 % |
| lat 30 deg: v_rel / crab / matched rate | 7.1132 / 3.21 / 213.0 | km/s / deg / Hz | ascending pass | speed change +1.01 % |
| lat 45 deg: v_rel / crab / matched rate | 7.1094 / 2.60 / 212.9 | km/s / deg / Hz | ascending pass | speed change +0.95 % |
| lat 60 deg: v_rel / crab / matched rate | 7.1056 / 1.81 / 212.8 | km/s / deg / Hz | ascending pass | speed change +0.90 % |
| lat 75 deg: v_rel / crab / matched rate | 7.1028 / 0.84 / 212.7 | km/s / deg / Hz | ascending pass | speed change +0.86 % |
| Equator crab, closed form atan(we Re sin i / (vg - we Re cos i)) | 3.71 | deg |  | vector result above |
| 100 um line spacing: delay / cross offset at equator | 85.3 / 1.18 | ms / px | 18.18 lines | 39.4 m |
| 500 um line spacing: delay / cross offset at equator | 426.5 / 5.90 | ms / px | 90.91 lines | 196.9 m |
| P2: altitude for square pixels at 244 Hz | 449.6 | km | bisection | payload.yaml sized at 450 km |
| P6: roll to double accessible width | 12.93 | deg | far-edge nadir angle 27.86 | planner max_off_nadir 14.928 |
| P6: far-edge GSD cross / along | 44.3 / 38.2 | m |  |  |
| Geolocation from FINE_POINT control error 0.007 deg | 62.7 | m | aocs.yaml | 1.88 GSD |
| Knowledge term: ST noise across boresight (6 arcsec) | 14.9 | m | aocs.yaml star_tracker |  |
| Knowledge term: ST noise about boresight (40 arcsec) at swath edge | 26.6 | m | aocs.yaml star_tracker |  |
| Knowledge term: ST low-frequency bias (3 arcsec) | 7.5 | m | aocs.yaml star_tracker |  |
| Knowledge term: Imager-to-tracker alignment, uncalibrated (15 arcsec) | 37.3 | m | aocs.yaml star_tracker |  |
| Knowledge term: Orbit position knowledge (assumed 10 m) | 10.0 | m | ASSUMPTION |  |
| Knowledge term: Time-tag error (assumed 1 ms, GPS-disciplined) | 7.0 | m | ASSUMPTION |  |
| Knowledge RSS (with alignment) | 50.3 | m |  | 1.51 GSD |
| Knowledge RSS after in-flight alignment calibration | 33.7 | m |  | 1.01 GSD |
| Variant: 30/200 arcsec tracker, across / about boresight | 74.6 / 133.0 | m | ASSUMPTION (AAC-ST200 figures as 1-sigma) | 30/6 x 14.9 = 74.6; 200/40 x 26.6 = 133 by hand |
| Variant: 30/200 arcsec tracker, RSS after / before alignment calibration | 153.2 / 157.7 | m |  | 4.59 / 4.72 GSD |
| Variant: no tracker, 0.3 deg knowledge, across / about boresight / RSS | 2686 / 718 / 2780 | m | ASSUMPTION (TENSOR-ADCS-MTQ listing) | 83 GSD |
| Across-boresight knowledge that alone uses the 2 GSD of PLR-10 | 26.9 | arcsec | 2 GSD / h | 2 x 13.4 arcsec |
| Imager current at a 5 V rail (P1-DR-18) | 1.1 | A | 5.5 W (`eps.yaml`) / 5 V (SIMERA-MS100, sister product; to be confirmed for the TriScape100) | hand |
| Free-running clock drift (12 ppm) per day | 1.04 | s | obdh.yaml clock_drift_ppm_nominal | 7.3 km along track |
| P7: pointing knowledge for 1 km | 0.112 | deg |  | 402 arcsec |
| Image displacement for 0.1 deg | 895 | m | manual 06 Sec. 2.4 | 26.8 GSD |
| Earth rotation rate 2 pi / sidereal day | 7.2921e-05 | rad/s |  |  |
| Equatorial surface speed | 465 | m/s |  |  |
| Flat-Earth cross-track growth 1/cos^2 at 15 deg | 1.07 |  |  |  |
| Flat-Earth cross-track growth 1/cos^2 at 30 deg | 1.33 |  |  |  |
| Flat-Earth cross-track growth 1/cos^2 at 45 deg | 2.00 |  |  |  |
| Edge/nadir GSD growth cross / along (513 km) | 1.081 / 1.038 |  |  |  |
| P8: time error equal to 1 GSD along track | 4.74 | ms | GSD / v_g |  |
| P8: time for 12 ppm drift to reach it | 395 | s |  | 6.6 min |

**Checks.** Slant range by the law of sines equals the law-of-cosines value at every altitude; spherical
edge GSDs exceed the flat values by 0.8 % (cross) and 0.3 % (along), the expected curvature correction at a
15° half-angle; flat swaths reproduce the manual 06 §2.2 table (268/273/283 km); the equatorial crab angle
by vector subtraction equals the closed form atan(ω_E R_E sin i /(v_g − ω_E R_E cos i)) = 3.71°; the
altitude for square pixels at 244 Hz (449.6 km) reproduces the 450 km at which `payload.yaml` sized the line
rate; small-angle and tangent geolocation agree to 0.1 m (H6).

**Assumptions [A].** Orbit position knowledge 10 m (1σ) [ASSUMPTION: GPS-class; S5 to confirm]. Time-tag
error 1 ms with GPS discipline [ASSUMPTION; S6/S7 to confirm]. Star-tracker terms projected at nadir; the
about-boresight term projected at the swath edge because ST1's boresight is anti-parallel to the imager's.

### Script `ch02_revisit.py` (C)

Ascending (day) half of each orbit sampled every 2 s for 50 days (two 25-day repeat cycles); 720 targets per
latitude circle; visit = sub-satellite point within the half-swath central angle 1.2336°. Cloud: clear
probability 0.3 per visit, independent [ASSUMPTION for Problem 5]; Monte Carlo seed 20261201.

swath 274.3 km; half-swath central angle 1.2336 deg; 50 days
| Latitude (deg) | Mean revisit (d) | Coverage estimate (d) | Median gap (d) | Longest gap (d) | Shortest gap (d) | Clear-view wait, MC (d) | Mean/p (d) |
|---|---|---|---|---|---|---|---|
| 0 | 9.40 | 9.40 | 4.00 | 21.00 | 4.003 | 28.1 | 31.3 |
| 15 | 9.08 | 9.07 | 4.00 | 21.00 | 4.003 | 26.6 | 30.3 |
| 30 | 8.12 | 8.12 | 4.00 | 16.99 | 4.003 | 23.6 | 27.1 |
| 45 | 6.60 | 6.59 | 4.00 | 16.99 | 4.003 | 19.1 | 22.0 |
| 60 | 4.58 | 4.58 | 4.00 | 8.99 | 4.003 | 13.3 | 15.3 |
| 75 | 2.13 | 2.13 | 0.98 | 4.00 | 0.984 | 6.1 | 7.1 |

**Checks.** Simulation and coverage-fraction estimate agree to 0.01 d at every latitude up to 60°, and at 75°
where swaths begin to overlap; the equator reproduces H5 (9.40 d estimate; 9.39 d in the baseline's coarser
simulation; median 4 d; longest 21 d = 25 − 4). The Monte Carlo cloud wait is shorter than mean revisit ÷ 0.3
because visits are uneven between targets (the simple ratio uses the pooled rate).

### Script `ch02_sun_glint.py` (C, A)

Sun-fixed equatorial frame; LTAN 10:01 (O1 NUMBER_LOG), so the node lies 29.75° west of the Sun's hour
circle; declinations 0, +23.44°, −23.44°; flat-sea specular geometry. Glint limit 20° is illustrative
[ASSUMPTION; Ch. 9 sets the operational value].

LTAN 10.017 h, node hour angle -29.75 deg, gate 10.0 deg, glint limit 20.0 deg (assumed)
| Case | SZA at equator (deg) | LST at equator (h) | Min SZA (deg) at lat | Gate met for lat | Min glint in swath (deg) at lat, side | Glint < 20 deg for lat | nadir glint - SZA max diff |
|---|---|---|---|---|---|---|---|
| equinox | 29.7 | 10.02 | 29.5 at -4.0 | -79.5 to 72.4 | 12.1 at -4.0, east | -21.3 to 12.9 | 7.82e-14 |
| june_solstice | 37.2 | 10.02 | 30.2 at 22.8 | -54.8 to 82.5 | 12.8 at 22.8, east | 5.9 to 39.1 | 7.82e-14 |
| december_solstice | 37.2 | 10.02 | 23.6 at -29.2 | -82.5 to 48.5 | 6.2 at -29.2, east | -48.9 to -9.4 | 8.88e-14 |

**Checks.** Glint angle at nadir equals the solar zenith angle to 1e−13 (specular geometry); the minimum
glint angle lies on the east (Sun) side of the track in all cases, as it must for a morning pass (the
specular point lies between the sub-satellite and sub-solar points). The PLAN.md WE 2.4 sign check ("west of
nadir") is corrected accordingly.


## Chapter 3 (from `analysis/NUMBERS_ch03.md`)

## P1 Chapter 3 — Numbers (first-order design, f-number and form trades)

Every computed number quoted in Chapter 3, produced by the scripts named below (run 2026-12-01,
working tree of that date; outputs in the `.out` and `.json` files beside each script). Each table is the
script's own printed output, pasted unchanged. Labels: **C** calculated from config values; **E** depends on
an EXTENSION in `EOSAT1_EXTENSIONS.md`; **A** depends on an ASSUMPTION stated below. The editor merges this
file into `NUMBERS.md`.

### Script `ch03_first_order.py` (C, E, A)

Inputs: `payload.yaml`, `geometry.yaml` (FOV 29.856°), X-02 (N = 2.8), SIMERA-TS100 optics.
Assumptions: filter effective index n* = 2.0 [ASSUMPTION; Ch. 8 replaces with the vendor value];
last-element-to-image distance 20 mm [ASSUMPTION]; Cassegrain F/1 primary and image 15 mm behind the
primary vertex [ASSUMPTION, a favourable choice]. Paraxial model group focal lengths 120 / 60 mm are a design
choice.

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| Image line length 8192 x 5.5 um | 45.056 | mm | payload.yaml |  |
| Full field of view | 29.856 | deg |  | geometry.yaml fov_deg 29.856 |
| Entrance-pupil diameter f/N | 30.2 | mm | N = 2.8 [X-02] |  |
| Image-space marginal half-angle atan(1/2N) | 10.12 | deg |  |  |
| Exact cone factor sin^2 U = 1/(1+4N^2) | 0.03090 |  |  | paraxial 1/4N^2 = 0.03189, ratio 0.9691 |
| Airy diameter 2.44 lambda N at 443 nm | 3.03 | um |  | vs 5.5 um pixel |
| Airy diameter 2.44 lambda N at 560 nm | 3.83 | um |  | vs 5.5 um pixel |
| Airy diameter 2.44 lambda N at 665 nm | 4.54 | um |  | vs 5.5 um pixel |
| Airy diameter 2.44 lambda N at 865 nm | 5.91 | um |  | vs 5.5 um pixel |
| cos^4 at 14.928 deg | 0.8717 |  |  |  |
| Relative illumination, exact disc integral (stop at lens) | 0.8784 |  | F/2.8 pupil | differs from cos^4 by +0.77 % |
| On-axis projected solid angle, numeric / closed form | 0.097083 / 0.097083 | sr | pi sin^2 U |  |
| Edge irradiance loss, any distortion-free lens with fixed pupil | 12.8 | % | cos(theta) x cos^3(theta) | telecentricity does not remove it |
| Shot-limited SNR factor at swath edge sqrt(cos^4) | 0.934 |  |  |  |
| Paraxial model: group focal lengths f1 / f2 | 120 / 60 | mm | design choice |  |
| Paraxial model: separation d for EFL 84.5 mm | 94.79 | mm | d = f1+f2-f1 f2/f | matrix EFL 84.50 |
| Paraxial model: stop behind group 1 | 34.79 | mm | front focal plane of group 2 |  |
| Paraxial model: back focal distance | 17.75 | mm | -A/C | closed form f2(f1-d)/(f1+f2-d) = 17.75 |
| Paraxial model: total track L1 to image | 112.5 | mm |  |  |
| Paraxial model: entrance pupil behind L1 / magnification | 49.0 / 1.408 | mm / - | stop imaged by group 1 |  |
| Paraxial model: stop diameter for 30.2 mm entrance pupil | 21.4 | mm |  |  |
| Paraxial model: chief-ray height at stop | 0.00e+00 | mm |  | zero: stop is the aperture stop |
| Paraxial model: image height at full field | 22.528 | mm |  | target 22.528 |
| Paraxial model: chief-ray angle in image space | 1.78e-15 | deg |  | telecentric |
| Paraxial model: clear aperture group 1 / group 2 | 56.3 / 51.4 | mm | |chief| + |marginal| | envelope 98.3 mm |
| CRA 0.00 deg: 665 nm shift chief / with F/2.8 cone | 0.00 / 1.29 | nm | n_eff = 2.0 [ASSUMPTION] |  |
| CRA 0.00 deg: last-element diameter (b = 20 mm) | 52.2 | mm | 2(y - b tan c) + b/N |  |
| CRA 5.00 deg: 665 nm shift chief / with F/2.8 cone | 0.63 / 1.91 | nm | n_eff = 2.0 [ASSUMPTION] |  |
| CRA 5.00 deg: last-element diameter (b = 20 mm) | 48.7 | mm | 2(y - b tan c) + b/N |  |
| CRA 10.00 deg: 665 nm shift chief / with F/2.8 cone | 2.51 / 3.75 | nm | n_eff = 2.0 [ASSUMPTION] |  |
| CRA 10.00 deg: last-element diameter (b = 20 mm) | 45.1 | mm | 2(y - b tan c) + b/N |  |
| CRA 14.93 deg: 665 nm shift chief / with F/2.8 cone | 5.54 / 6.72 | nm | n_eff = 2.0 [ASSUMPTION] |  |
| CRA 14.93 deg: last-element diameter (b = 20 mm) | 41.5 | mm | 2(y - b tan c) + b/N |  |
| Check: small-angle shift lam theta^2/(2 n^2) at 14.93 deg, 665 nm | 5.64 | nm |  | exact 5.54 |
| P3: 665 nm filter at 10 deg chief ray | 2.51 | nm | n_eff 2.0 | n_eff 1.8: 3.10 |
| Edge (non-telecentric) cone shift as fraction of 30 nm 665 band | 22 | % |  |  |
| Cassegrain (F/1 primary): secondary magnification | 2.80 |  | f / f_primary |  |
| Cassegrain: mirror separation | 18.29 | mm | d = (m f1 - b)/(m+1) |  |
| Cassegrain: obscuration ratio on axis | 0.394 |  |  |  |
| Cassegrain: obscuration ratio for 29.856 deg field | 0.717 |  |  | secondary larger than primary if > 1 |
| Image line / aperture diameter | 1.49 |  | 45.056 / 30.2 | focal plane larger than the beam |
| P1: focal length for 10 m GSD | 282.2 | mm | p h / GSD |  |
| P1: N for Q = 1 at 665 nm, and D | 8.27 / 34.1 | - / mm | N = p/lambda |  |
| P1: image line for 273.5 km swath | 150.4 | mm |  |  |
| P5: two lenses 100/50 mm, 30 mm apart: EFL / BFD | 41.67 / 29.17 | mm | matrices | closed form 41.67 / 29.17 |
| P7: TriScape100 GSD / swath at 513 km | 4.86 / 19.9 | m / km | SIMERA-TS100 optics |  |
| P7: TriScape100 f-number; signal per pixel relative to EOSAT-1 | 6.11 / 0.210 |  | (2.8/6.1)^2 |  |
| Envelope length left after the 112.5 mm paraxial track | 64.0 | mm | 176.5 mm envelope | baffle, FPA, cooler, electronics |
| Envelope width minus group-1 clear aperture | 42.0 | mm | 98.3 mm | barrel walls and mounts |
| SpaceCDF aperture criteria: f/8 / 1.22 lambda h / GSD (550 nm) | 10.56 / 10.31 | mm | size_optical_imager | radiometric need is 30.2 mm |

**Checks.** Matrix EFL and BFD equal the closed forms f1f2/(f1+f2−d) and f2(f1−d)/(f1+f2−d); chief-ray
height at the stop is zero and its image-space angle is zero (telecentric) to machine precision; the traced
image height equals 22.528 mm; the on-axis projected solid angle by numerical integration equals π sin²U;
the exact relative illumination differs from cos⁴ by +0.77 %, the expected finite-pupil correction; the
small-angle filter shift (5.64 nm) brackets the exact 5.54 nm.

### Script `ch03_fnumber_trade.py` (E)

Same radiometric and MTF models as `00_baseline_check.py`; the script asserts that N = 2.8 reproduces the H3
SNR and H4 system MTF exactly.

Check: N = 2.8 reproduces H3 SNR and H4 system MTF (asserted).
| N | D (mm) | SNR 443 | SNR 865 | SNR 865 at 1 km | Ltyp(560) well fill | MTF_diff 443 | MTF_diff 865 | MTF_sys 865 | Q 865 | DOF 443 (+/- um) | Lmax(443) fill |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2.0 | 42.2 | 147.2 | 58.8 | 1762 | 0.879 | 0.898 | 0.801 | 0.364 | 0.31 | 3.5 | 5.27 |
| 2.4 | 35.2 | 122.0 | 47.6 | 1426 | 0.611 | 0.877 | 0.761 | 0.346 | 0.38 | 5.1 | 3.66 |
| 2.8 | 30.2 | 103.8 | 39.5 | 1183 | 0.449 | 0.857 | 0.722 | 0.328 | 0.44 | 6.9 | 2.69 |
| 3.2 | 26.4 | 90.1 | 33.4 | 1000 | 0.344 | 0.836 | 0.683 | 0.310 | 0.50 | 9.1 | 2.06 |
| 4.0 | 21.1 | 70.7 | 24.8 | 742 | 0.220 | 0.796 | 0.606 | 0.276 | 0.63 | 14.2 | 1.32 |
| 4.8 | 17.6 | 57.7 | 19.1 | 571 | 0.153 | 0.755 | 0.531 | 0.241 | 0.75 | 20.4 | 0.92 |
| 5.6 | 15.1 | 48.2 | 15.1 | 452 | 0.112 | 0.715 | 0.458 | 0.208 | 0.88 | 27.8 | 0.67 |
N where SNR(865, 1 km) = 600: 4.64; N where SNR(443, 1 km) = 1000: 7.55; N where Ltyp(560) fills 50 % of the well: 2.65
Full-resolution SNR(865) at N = 4.64: 20.0 (0.51 of the N = 2.8 value)

**Checks.** Signal scales as 1/N² (147.2 → 103.8 SNR at 443 nm follows the read-noise-modified √ law);
diffraction MTF falls linearly with N at small x; DOF ∝ N².

### Script `ch03_trade.py` (judgement scores, computed totals)

| Criterion | Weight | R | C | T |
|---|---|---|---|---|
| Field coverage and image quality over 29.9 deg | 0.25 | 5 | 2 | 3 |
| Fit in the 1.5U envelope | 0.15 | 4 | 4 | 1 |
| Mass within 1.1 kg | 0.10 | 3 | 4 | 3 |
| Filter incidence (telecentricity) | 0.10 | 5 | 3 | 3 |
| Stray light and obscuration | 0.10 | 4 | 2 | 4 |
| Focus stability with temperature | 0.10 | 3 | 3 | 5 |
| Maturity, procurement and cost | 0.15 | 4 | 3 | 2 |
| Chromatic correction 443-865 nm | 0.05 | 3 | 4 | 5 |
| Weighted total | 1.00 | 4.10 | 2.95 | 2.95 |
One-at-a-time +/-20 %: winner always {'R refractive'}, smallest margin 1.053
Monte Carlo win fractions [1.0, 0.0, 0.0], smallest margin 0.913
P4 mass x2 totals [4.0, 3.045, 2.955]

**Checks.** Weights sum to 1; the ranking holds for every one-at-a-time ±20 % change and for all 20 000
random weight sets (seed 2026); doubling the mass weight leaves R first (Problem 4).


## Chapter 4 (from `analysis/NUMBERS_ch04.md`)

## P1 Chapter 4 — Numbers (diffraction, wavefront budget, focus, colour)

Every computed number quoted in Chapter 4, produced by the scripts named below (run 2026-12-01,
working tree of that date; outputs in the `.out` and `.json` files beside each script). Each table is the
script's own printed output, pasted unchanged. Labels: **C** calculated from config values; **E** depends on
an EXTENSION in `EOSAT1_EXTENSIONS.md`; **A** depends on an ASSUMPTION stated below. The editor merges this
file into `NUMBERS.md`.

### Script `ch04_diffraction.py` (E)

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| 443 nm: cutoff 1/(lambda N) | 806 | cy/mm | N 2.8 | Nyquist 90.91 cy/mm; ratio 8.87 |
| 443 nm: diffraction MTF at Nyquist closed / numeric | 0.8567 / 0.8568 |  | H4 | diff 2.2e-05 |
| 443 nm: Q = lambda N / p | 0.23 |  |  |  |
| 443 nm: optics MTF at the sampling frequency 1/p | 0.715 |  |  | energy that can alias |
| 443 nm: first Airy dark ring radius 1.22 lambda N | 1.51 | um |  | pixel half-width 2.75 um |
| 560 nm: cutoff 1/(lambda N) | 638 | cy/mm | N 2.8 | Nyquist 90.91 cy/mm; ratio 7.02 |
| 560 nm: diffraction MTF at Nyquist closed / numeric | 0.8191 / 0.8192 |  | H4 | diff 5.2e-05 |
| 560 nm: Q = lambda N / p | 0.29 |  |  |  |
| 560 nm: optics MTF at the sampling frequency 1/p | 0.642 |  |  | energy that can alias |
| 560 nm: first Airy dark ring radius 1.22 lambda N | 1.91 | um |  | pixel half-width 2.75 um |
| 665 nm: cutoff 1/(lambda N) | 537 | cy/mm | N 2.8 | Nyquist 90.91 cy/mm; ratio 5.91 |
| 665 nm: diffraction MTF at Nyquist closed / numeric | 0.7855 / 0.7855 |  | H4 | diff 2.3e-05 |
| 665 nm: Q = lambda N / p | 0.34 |  |  |  |
| 665 nm: optics MTF at the sampling frequency 1/p | 0.577 |  |  | energy that can alias |
| 665 nm: first Airy dark ring radius 1.22 lambda N | 2.27 | um |  | pixel half-width 2.75 um |
| 865 nm: cutoff 1/(lambda N) | 413 | cy/mm | N 2.8 | Nyquist 90.91 cy/mm; ratio 4.54 |
| 865 nm: diffraction MTF at Nyquist closed / numeric | 0.7219 / 0.7220 |  | H4 | diff 2.0e-05 |
| 865 nm: Q = lambda N / p | 0.44 |  |  |  |
| 865 nm: optics MTF at the sampling frequency 1/p | 0.458 |  |  | energy that can alias |
| 865 nm: first Airy dark ring radius 1.22 lambda N | 2.95 | um |  | pixel half-width 2.75 um |
| Annulus formula, eps 0 at x 0.5 vs clear closed form | 0.3910 / 0.3910 |  |  | identical |
| P2: MTF at x = 0.5, eps = 0.3: overlap formula / grid | 0.3371 / 0.3371 |  | 1500 x 1500 grid | clear 0.3910; ratio 0.862 |
| Annulus eps 0.3: MTF at x 0.1 / 0.25 / 0.75 | 0.819 / 0.563 / 0.159 |  |  | clear 0.873 / 0.685 / 0.144 |
| Annulus eps 0.5: MTF at x 0.1 / 0.25 / 0.75 | 0.746 / 0.377 / 0.192 |  |  | clear 0.873 / 0.685 / 0.144 |
| Obscured eps 0.4 at Nyquist, 443 nm | 0.762 |  |  | clear 0.857 |
| Obscured eps 0.4 at Nyquist, 865 nm | 0.543 |  |  | clear 0.722 |
| Rayleigh angle 1.22 lambda/D projected to ground, 443 nm | 9.2 | m | D 30.2 mm, 513 km | vs GSD 33.39 m |
| Rayleigh angle 1.22 lambda/D projected to ground, 865 nm | 17.9 | m | D 30.2 mm, 513 km | vs GSD 33.39 m |
| 443 nm: encircled energy in a circle of the pixel's area | 0.914 |  | 1 - J0^2 - J1^2 |  |
| 560 nm: encircled energy in a circle of the pixel's area | 0.905 |  | 1 - J0^2 - J1^2 |  |
| 665 nm: encircled energy in a circle of the pixel's area | 0.872 |  | 1 - J0^2 - J1^2 |  |
| 865 nm: encircled energy in a circle of the pixel's area | 0.838 |  | 1 - J0^2 - J1^2 |  |
| 1 wave of spherical W040 (max dW/drho = 4): max transverse error at 665 nm | 14.90 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| 1 wave of coma W131 (max 3): max transverse error at 665 nm | 11.17 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| 1 wave of astigmatism W222 (max 2): max transverse error at 665 nm | 7.45 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| 1 wave of field curvature W220 (max 2): max transverse error at 665 nm | 7.45 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| 1 wave of distortion W311 (1): max transverse error at 665 nm | 3.72 | um | eps = 2 N lambda dW/drho | pixel 5.5 um |
| N for Q = 2 at 443 nm; aperture; signal vs F/2.8 | 24.8 / 3.4 mm / 0.0127 |  | N = 2p/lambda |  |
| N for Q = 2 at 665 nm; aperture; signal vs F/2.8 | 16.5 / 5.1 mm / 0.0287 |  | N = 2p/lambda |  |

**Checks.** Closed-form clear-pupil MTF agrees with the 1024² numerical autocorrelation of H4 to 5e−5; the
annulus overlap formula at ε = 0 equals the clear closed form; at ε = 0.3, x = 0.5 the overlap formula and a
1500² grid agree to 1e−4; cutoff/Nyquist = 2/Q.

### Script `ch04_wfe_budget.py` (E, A)

Random Zernike mixes Z4–Z11 (Noll), 120 mixes (seed 4), 360² pupil grid, both directions averaged.
Allocation (design 30, fabrication 35, alignment 30, environment 25 nm rms) is a P1 proposal [ASSUMPTION
until the lens supplier's tolerance analysis replaces it].

| Band (nm) | x = nu/nu_c at Nyquist | grid diffraction MTF | closed form | sigma for ratio 0.75 (waves) | (nm) | sigma for ratio 0.5 (waves) | (nm) | Strehl at sigma_0.75 (Marechal) |
|---|---|---|---|---|---|---|---|---|
| 443 | 0.1128 | 0.8571 | 0.8567 | 0.1671 | 74.02 | 0.2806 | 124.3 | 0.3321 |
| 560 | 0.1425 | 0.8194 | 0.8191 | 0.1395 | 78.09 | 0.2313 | 129.6 | 0.4641 |
| 665 | 0.1693 | 0.7858 | 0.7855 | 0.1231 | 81.87 | 0.2024 | 134.6 | 0.5497 |
| 865 | 0.2202 | 0.7219 | 0.7219 | 0.1035 | 89.57 | 0.1681 | 145.4 | 0.6549 |

| Allocation term | nm rms |
|---|---|
| Design residual (field average) | 30 |
| Fabrication (surface figure, index, centring) | 35 |
| Assembly and alignment | 30 |
| Environment (launch shift, thermal, gravity release) | 25 |
| RSS total | 60.4 |

allocation at 443 nm: sigma 0.1364 waves, mean ratio 0.821, worst of 120 mixes 0.725, Strehl (Marechal) 0.480
allocation at 560 nm: sigma 0.1079 waves, mean ratio 0.838, worst of 120 mixes 0.763, Strehl (Marechal) 0.632
allocation at 665 nm: sigma 0.0908 waves, mean ratio 0.852, worst of 120 mixes 0.793, Strehl (Marechal) 0.722
allocation at 865 nm: sigma 0.0698 waves, mean ratio 0.875, worst of 120 mixes 0.829, Strehl (Marechal) 0.825
Strehl check (defocus, 0.05 waves rms): direct 0.9052, Marechal 0.9060

**Checks.** σ = 0 reproduces the closed-form diffraction MTF to 4e−4 (grid); the computed Strehl of 0.05 wave
rms defocus (0.9052) agrees with the Maréchal value (0.9060). Conclusion: a 60.4 nm rms total keeps the
mean aberration factor ≥ 0.82 in every band, so A-01 = 0.75 is a conservative allocation; the 443 nm band
binds (σ for 0.75 is 74.0 nm there against 89.6 nm at 865 nm).

### Script `ch04_focus.py` (E, A)

Assumptions: crown glass α = 7.1e−6 /K, dn/dT = 1.7e−6 /K, n = 1.517; aluminium α = 23.6e−6 /K; titanium
α = 8.6e−6 /K; barrel length taken equal to f; Sellmeier coefficients of N-BK7 / F2 type for the colour
estimate [ASSUMPTION: handbook-class values, not verified against a catalogue this pass; the open catalogue
check was refused for lack of approval]. Design-residual profile 20 + 30h² nm rms (field mean 30 nm).

| Quantity | Value | Unit | Inputs | Check |
|---|---|---|---|---|
| 443 nm: quarter-wave depth of focus +/-2 lambda N^2 | 6.9 | um |  | MTF ratio there 0.952 |
| 443 nm: defocus for 10 % MTF loss at Nyquist | 10.1 | um | exact defocused OTF | 1.46 x quarter-wave |
| 560 nm: quarter-wave depth of focus +/-2 lambda N^2 | 8.8 | um |  | MTF ratio there 0.929 |
| 560 nm: defocus for 10 % MTF loss at Nyquist | 10.5 | um | exact defocused OTF | 1.20 x quarter-wave |
| 665 nm: quarter-wave depth of focus +/-2 lambda N^2 | 10.4 | um |  | MTF ratio there 0.907 |
| 665 nm: defocus for 10 % MTF loss at Nyquist | 10.8 | um | exact defocused OTF | 1.04 x quarter-wave |
| 865 nm: quarter-wave depth of focus +/-2 lambda N^2 | 13.6 | um |  | MTF ratio there 0.865 |
| 865 nm: defocus for 10 % MTF loss at Nyquist | 11.6 | um | exact defocused OTF | 0.85 x quarter-wave |
| Check: OTF routine at W020 = 0 vs closed form, 443 nm | 0.8567 |  |  | 0.8567 closed form |
| P5: MTF ratio at Nyquist for 8 um defocus, 443 nm | 0.937 |  |  | 8 um > 6.9 um quarter-wave limit |
| aluminium 6061: barrel image-plane motion | 1.99 | um/K | f x alpha |  |
| aluminium 6061: net defocus rate | 1.67 | um/K | barrel - lens focal shift |  |
| aluminium 6061: allowed bulk change for half the 443 nm DOF | +/-2.1 | K |  |  |
| titanium Ti-6Al-4V: barrel image-plane motion | 0.73 | um/K | f x alpha |  |
| titanium Ti-6Al-4V: net defocus rate | 0.40 | um/K | barrel - lens focal shift |  |
| titanium Ti-6Al-4V: allowed bulk change for half the 443 nm DOF | +/-8.6 | K |  |  |
| Thermal glass constant gamma = (dn/dT)/(n-1) - alpha_g | -3.81 | 1e-6/K | assumed crown data |  |
| Lens focal-length change df/dT = -f gamma | 0.32 | um/K |  |  |
| Barrel CTE for a passively athermal singlet (alpha = -gamma) | 3.81 | 1e-6/K |  | below titanium (8.6) |
| Crown singlet: focal length 443 / 865 nm (f = 84.5 at 665) | 82.585 / 85.242 | mm | assumed Sellmeier | spread 2658 um |
| Thin achromat (443 & 865 equalised): focal lengths 443/560/665/865 | 84.7084 / 84.4737 / 84.5000 / 84.7084 | mm |  | secondary spectrum 235 um |
| Secondary spectrum vs 443 nm quarter-wave DOF | 33.8 | x |  | needs apochromatic correction |
| Strehl at quarter-wave defocus (Marechal, rms = W020/sqrt 12) | 0.814 |  |  |  |
| P7: Al barrel allowance if the full 443 nm quarter-wave DOF is thermal | +/-4.2 | K |  |  |
| Achromat: 560 nm focus short of the 443/865 nm focus | 235 | um |  |  |
| Achromat: 665 nm focus short of the 443/865 nm focus | 208 | um |  |  |
| P6: distortion giving 1 GSD (1 px) at the swath edge | 0.0244 | % | 1 px / 22.528 mm |  |
| P3: lateral colour (443 vs 865) for 0.2 px at the edge | 1.10 um = 49 ppm |  |  | fraction of image height |
| 443 nm: polychromatic optics x detector MTF at Nyquist, axis / edge | 0.459 / 0.413 |  | allocation model | diffraction x detector 0.545 |
| 560 nm: polychromatic optics x detector MTF at Nyquist, axis / edge | 0.447 / 0.405 |  | allocation model | diffraction x detector 0.521 |
| 665 nm: polychromatic optics x detector MTF at Nyquist, axis / edge | 0.435 / 0.398 |  | allocation model | diffraction x detector 0.500 |
| 865 nm: polychromatic optics x detector MTF at Nyquist, axis / edge | 0.409 / 0.379 |  | allocation model | diffraction x detector 0.460 |
| 443 nm: aberration factor (allocation model / diffraction), axis / edge | 0.841 / 0.757 |  |  | A-01 = 0.75 |
| 560 nm: aberration factor (allocation model / diffraction), axis / edge | 0.857 / 0.777 |  |  | A-01 = 0.75 |
| 665 nm: aberration factor (allocation model / diffraction), axis / edge | 0.869 / 0.795 |  |  | A-01 = 0.75 |
| 865 nm: aberration factor (allocation model / diffraction), axis / edge | 0.890 / 0.825 |  |  | A-01 = 0.75 |
| Filter-substrate thickness difference to cancel the secondary spectrum | 745 | um | n = 1.46 assumed | t = dz / (1 - 1/n) |

**Checks.** The defocused-OTF routine at W020 = 0 returns the closed-form 0.8567; the quarter-wave Strehl
(0.81 by Maréchal for λ/4 PV defocus) is consistent with the 5–14 % MTF loss at Nyquist, which grows with x;
the athermal condition α_barrel = −γ makes the net rate zero by construction; the achromat solution has equal
focal lengths at 443 and 865 nm (84.7084 mm) and 84.5000 at 665 nm, as specified.


## Chapter 5 (from `analysis/NUMBERS_ch05.md`)

## P1 Chapter 5 — number log

Script: `analysis/ch05_detector.py` (run 2026-12-01; output `ch05_detector.out`, data `ch05_detector.json`).
Inputs: `sim/configs/eosat1/` (payload, tcs, orbit, mission), `00_baseline_check.json`, X-02/X-04/X-05/X-07,
[PVEDU-SI] silicon absorption, [EMBERGER2024] damage rate, D3 NUMBERS 8-17/8-19. Label key as NUMBERS.md:
C calculated from config, E depends on an extension, A depends on an assumption.

### Assumptions introduced in this chapter

| ID | Assumption | Value | Where used | What would replace it |
|---|---|---|---|---|
| A5-1 | (1−R)·F for the implied collection depth | 0.9 | D1 | Device data |
| A5-2 | Dark-current doubling temperature | 7 K | D4, D7, Fig 5.5 | Measured dark vs T in TVAC (DET-07) |
| A5-3 | Internal sink for cooler power | +12 °C (tcs.yaml derivation) | D4 | S2 network results (Ch. 12 uses them) |
| A5-4 | 1 MeV neutron NIEL in Si | 2.04 × 10⁻³ MeV cm²/g | D7 | ECSS-E-HB-10-12A table value |
| A5-5 | Pixel depleted depth | 3 µm | D7 | Device data |

### Results

| # | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| 5-1 | Absorption depth 1/α at 443/560/665/865 nm | 0.34 / 1.73 / 4.04 / 21.96 | µm | C | Log-interpolation between tabulated points; 560 nm is a table point (5.78e3 cm⁻¹ → 1.73 µm) ✓ |
| 5-2 | Fraction absorbed in 5/10/15/40 µm at 865 nm | 0.204 / 0.366 / 0.495 / 0.838 | — | C | Limit d→∞ → 1 ✓ |
| 5-3 | Collection depth implied by X-04 QE at 865 nm | 8.9 | µm | E, A5-1 | Inverse of 5-2 formula reproduces QE 0.30 ✓ |
| 5-4 | QE limit at 865 nm, 5 µm, ×0.9 | 0.183 | — | A5-1 | 0.9 × 0.204 ✓ |
| 5-5 | Noise budget at Ltyp, 4.098 ms: SNR 443/560/665/865 | 103.8 / 131.7 / 88.0 / 39.5 | — | E | Asserted equal to H3 in script ✓; below √S (106.7/134.0/91.3/45.2) ✓ |
| 5-6 | Read-noise share of variance | 5.2 / 3.4 / 7.0 / 23.3 | % | E | Shares sum to 100 % ✓ |
| 5-7 | Well fill at Ltyp | 28.4 / 44.9 / 20.8 / 5.1 | % | E | S/40 000 ✓ |
| 5-8 | Quantisation step, noise, read noise in DN | 9.77 e⁻/DN, 2.82 e⁻, 2.56 DN | | E | q/√12 ✓ |
| 5-9 | Dark per 4.098 ms at −15 °C | 0.820 | e⁻ | E | 200 × 0.004098 ✓ |
| 5-10 | PTC recovery (seed 1288): K, σd, η | 0.1023 DN/e⁻ (true 0.1024, −0.14 %), 24.95 e⁻ (true 25.02), 0.601 (true 0.600) | | E | Recovers the generating values within 0.3 % (second method: known truth) ✓ |
| 5-11 | Td from generation law at 258 K / 285 K; diffusion law 258 K | 6.71 / 8.11; 3.35 | K | C | Bracket the assumed 7 K (A5-2) ✓ |
| 5-12 | Dark rate at −20/−16/−15/−10/−3/0/+11.5 °C | 121.9 / 181.1 / 200.0 / 328.1 / 656.3 / 883.3 / 2758 | e⁻/s | E, A5-2 | Ratio +11.5/−15 = 13.79 = 2^(26.5/7) ✓ |
| 5-13 | Dark per dwell at same temperatures | 0.50 / 0.74 / 0.82 / 1.34 / 2.69 / 3.62 / 11.30 | e⁻ | E, A5-2 | ×0.004098 ✓ |
| 5-14 | Dark shot / read noise, −15 °C and +11.5 °C | 0.036 / 0.134 | — | E | √(0.82)/25, √(11.3)/25 ✓ |
| 5-15 | SNR 865 nm at −15 °C and +11.5 °C | 39.50 / 39.43 | — | E | Limit dark→0 returns H3 ✓ |
| 5-16 | Temperature where dark shot = read at 4.1 ms | +52.0 | °C | E, A5-2 | Inverse law ✓ |
| 5-17 | Integration for dark shot = read: −15 °C / +11.5 °C | 3.12 / 0.227 | s | E | 625/200, 625/2758 ✓ |
| 5-18 | Offset change for 5 K drift, −15 °C / +11.5 °C | 0.525 / 7.243 e⁻ (0.026 / 0.354 % of 865 signal) | | E, A5-2 | Equals Ch. 12's 0.53 / 7.24 e⁻ ✓ |
| 5-19 | Cooler lift at 15 W, floor, margin at −15 °C | 31.24 K, −19.24 °C, 4.24 K | | C | Equals tcs.yaml comment "sink +12 imaging 31.24 K → −19.24 °C" ✓ |
| 5-20 | Cooler input needed at −20/−15/−10/−8/−5/0 °C | 15.76 / 11.14 / 7.39 / 6.12 / 4.46 / 2.29 | W | C, A5-3 | Inverse of tcs_basic law; P(−15) < 15 W consistent with 5-19 ✓ |
| 5-21 | Heat to lift at −15 °C imaging; Carnot COP | 24.50 W; 9.56 | | C | 0.833 × 27 + 2 ✓; 258.15/27 ✓ |
| 5-22 | TDI stages for SNR 100 at 865 nm: CCD / digital | 6 (108.0) / 7 (104.5) | — | E | M = 1 returns 39.50 (H3) ✓; M = 32 → 254.5 vs √(32S) = 255.8 ✓ |
| 5-23 | TDI slip per stage at 244 Hz; total and MTF at M = 6 | 0.136 px; 0.814 px, 0.749 | | C | 1 − 210.9/244 ✓ |
| 5-24 | Cross-track Earth-rotation velocity at equator; drift at M = 6 | 455.9 m/s; 0.336 px | | C | v_rot·sin(track angle 101.09°) ✓ |
| 5-25 | CTE for <1 % loss, 8192 / 4096 / 2048 transfers | 0.99999877 / 0.99999755 / 0.99999509 | — | C | CTE^n = 0.99 ✓ |
| 5-26 | Loss at CTI 1e-6 / 1e-5 / 1e-4, 8192 transfers | 0.82 / 7.87 / 55.9 | % | C | ≈ n·CTI for small CTI (0.82 %) ✓ |
| 5-27 | Same, 4096 transfers | 0.41 / 4.01 / 33.6 | % | C | ✓ |
| 5-28 | DDD Si, 3 yr, 2.5 mm Al | 4.454 × 10⁷ | MeV/g | D3 | 4.63e9 × 0.00962 = D3 8-19 TNID 4.45e7 ✓ |
| 5-29 | Φeq (1 MeV n) | 2.18 × 10¹⁰ | cm⁻² | A5-4 | DDD/NIEL ✓ |
| 5-30 | ΔI at 20 °C (α = 8.2e-17 / 1.11e-16 A/cm) | 1014 / 1373 | e⁻/s | A5-4, A5-5 | Dimensional A cm⁻¹·cm⁻²·cm³ ✓; two published rates within ×1.35 ✓ |
| 5-31 | ΔI at −15 °C; EOL dark; growth | 31.7 (42.9) e⁻/s; 232 e⁻/s; ×1.16 | | A5-2…5 | Growth factor equal at both temperatures (same law) ✓ |
| 5-32 | ΔI uncooled; EOL dark | 437 (592) e⁻/s; 3195 e⁻/s | | A | ✓ |
| 5-33 | Pixel rate per band / total; bit rate | 2.00 / 8.00 Mpx/s; 95.9 Mbit/s | | C | Equals payload.yaml data_rate_mbps 96 ✓ |
| 5-34 | Pixel time per port, 4 ports | 2.0 | µs | C | ✓ |
| 5-35 | Dynamic range FW/σr | 1600 (64.1 dB) | — | E | ✓ |
| 5-36 | HawkEye 10 µm vs 5.5 µm signal ratio | 3.31 | — | C | (10/5.5)² ✓ |


## Chapter 6 (from `analysis/NUMBERS_ch06.md`)

## P1 Chapter 6 — number log

Script: `analysis/ch06_radiometry.py` (run 2026-12-01; output `ch06_radiometry.out`, data `ch06_radiometry.json`).
Inputs: `payload.yaml`, `00_baseline_check.json` (H1–H3), X-02/X-04/X-05/X-06/X-07, IOCCG-13 Table 4.1
(Ltyp, Lmax, Lmin, Lhigh, SNR-spec, verified by WebFetch 2026-12-01), IOCCG-1 §5.1.3 NEΔL targets,
MEISTER2011 (2 % pre-launch), Chapter 2 (LTAN 10.017 h, SZA 29.7° at the equator at equinox).

### Assumptions introduced in this chapter

| ID | Assumption | Value | Where used |
|---|---|---|---|
| A6-1 | AR reflectance per surface, 20 surfaces | 0.6 / 0.4 / 0.4 / 0.6 % | R5 |
| A6-2 | Internal glass transmittance | 0.90 / 0.97 / 0.98 / 0.98 | R5 |
| A6-3 | Strip-filter peak (in-band mean) | 0.82 / 0.85 / 0.85 / 0.83 | R5; Ch. 8 S3 uses 0.83 |
| A6-4 | Detector window | 0.99 | R5 |
| A6-5 | Reference SZA for Ltyp; radiance ∝ cos θs | 30° | R7 |
| A6-6 | Constant local solar time along the orbit (latitude band) | 10.017 h, hour angle −29.75° | R7 |
| A6-7 | Uncertainty-budget terms marked "Assumed" in Table 6.6 | see table | R8 |

### Results

| # | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| 6-1 | D, A_ap, Ω_px, etendue | 30.18 mm, 7.153 × 10⁻⁴ m², 4.237 × 10⁻⁹ sr, 3.030 × 10⁻¹² m² sr | | E | Image-side p²π/(4N²) equal to the last digit ✓ |
| 6-2 | Ltyp 443 / 865 in mW cm⁻² µm⁻¹ sr⁻¹ | 7.02 / 0.45 | | C | ×0.1 unit factor (dimensional) ✓; PACE-SDT units |
| 6-3 | Photon rate at 865 nm: aperture / pixel; e⁻ per dwell | 2.375 × 10⁶ / 1.663 × 10⁶ s⁻¹; 2044 | | E | ×τ, ×t×QE returns H3 signal ✓ |
| 6-4 | Signal etendue route 443/560/665/865 | 11 374 / 17 946 / 8 334 / 2 044 | e⁻ | E | Asserted equal to H3 ✓ |
| 6-5 | Signal exact cone | 11 023 / 17 392 / 8 077 / 1 981 | e⁻ | E | Ratio 0.9691 = 4N²/(1+4N²) in all bands ✓ |
| 6-6 | Image irradiance at Ltyp | 0.0914 / 0.0856 / 0.0346 / 0.0126 | W m⁻² | E | ✓ |
| 6-7 | Responsivity (e⁻ per W m⁻² µm⁻¹ sr⁻¹ at 4.098 ms); 560/443 ratio | 162.0 / 529.4 / 520.9 / 454.3; 3.27 | | E | ✓ |
| 6-8 | Hand check 443: L_band, π/4N², E, P, photons, e⁻, photon energy | 1.404 W m⁻² sr⁻¹, 0.10018, 0.09142 W m⁻², 2.766 pW, 25 276, 11 374, 4.484 × 10⁻¹⁹ J | | E | Second method equal to script ✓ |
| 6-9 | n and √n for 300 m / 1 km | 80.7 (8.98) / 896.9 (29.95) | | C | (300/33.39)² ✓ |
| 6-10 | SNR pixel / 300 m / 1 km | see Table 6.3 (103.8/933/3109 … 39.5/355/1183) | | E | Asserted equal to H3 ✓ |
| 6-11 | 1 km margin vs IOCCG-13 | 3.11 / 3.94 / 2.64 / 1.97 | | E | ✓ |
| 6-12 | Aggregate side meeting spec | 322 / 254 / 379 / 507 | m | E | (side/GSD)² = (spec/SNR)² ✓ |
| 6-13 | NEΔL pixel / 2×2 / 300 m / 1 km | 0.676/0.338/0.0753/0.0226; 0.257/0.129/0.0287/0.0086; 0.182/0.091/0.0202/0.0061; 0.114/0.057/0.0127/0.0038 | W m⁻² µm⁻¹ sr⁻¹ | E | NEΔL·SNR = Ltyp ✓ |
| 6-14 | SNR at 2.0 ms pixel / 1 km; gain of full dwell | 70.6/2114, 90.4/2707, 59.3/1777, 24.7/740; ×1.471/1.457/1.484/1.599 | | E | Shot-limited bound √(4.098/2) = 1.431 ≤ gains ✓ |
| 6-15 | 865 nm 1 km margin at 2.0 ms | 1.23 | | E | 740/600 ✓ |
| 6-16 | Smear at 2.0 ms; MTF at Nyquist | 0.422 px; 0.929 | | C | Same as Ch. 7 M6 (0.3046/0.328) ✓ |
| 6-17 | L_sat | 246.9 / 75.6 / 76.8 / 88.1 | W m⁻² µm⁻¹ sr⁻¹ | E | Lmax/L_sat = H3 Lmax fill ✓ |
| 6-18 | L_sat / Ltyp; / Lhigh | 3.52/2.23/4.80/19.57; 2.44/1.45/2.02/5.50 | | E | All > 1 vs Lhigh (IOCCG-13 §4.8.1 met) ✓ |
| 6-19 | Fill at Lmin / Lhigh / Lmax | 0.170/0.409/2.69; 0.251/0.688/8.51; 0.130/0.495/6.98; 0.025/0.182/3.78 | | E | ✓ |
| 6-20 | Dwell for Lmax at 90 % FW; SNR pixel / 1 km | 1.371 ms 57.1/1711; 0.433 ms 37.7/1130; 0.528 ms 26.0/779; 0.975 ms 14.5/435 | | E | Signal scales with t ✓ |
| 6-21 | Transmittance budget product vs X-05 | 0.648 / 0.753 / 0.761 / 0.714 (−0.3/+4.6/+5.7/+2.0 %) | | A6-1…4 | ✓ |
| 6-22 | Gain options: e⁻/DN, max e⁻, qnoise, read in DN, SNR865 | 9.77/39 990/2.82/2.56/39.50; 12.50/51 188/3.61/2.00/39.47; 25.00/102 375/7.22/1.00/39.18 | | E | q/√12 ✓ |
| 6-23 | SZA where SNR_1km = spec: 865 / 665 / 443 | 71.6 / 80.6 / 83.2 | deg | A6-5 | Monotonic in SZA ✓ |
| 6-24 | Latitude band with SNR_1km(865) ≥ 600 | equinox ±68.7°; June 42.7° S–90° N; December 90° S–42.7° N | | A6-5, A6-6 | Symmetric at equinox, mirrored at solstices ✓ |
| 6-25 | Uncertainty RSS; margin; dominant share | 3.01 %; 1.99 points; 44 % (pre-flight cal) | | A6-7 | RSS of listed terms ✓ |
| 6-26 | Ltyp(560) interpolated vs 555 | 32.86 (−3.1 %) | W m⁻² µm⁻¹ sr⁻¹ | C | Ch. 8 S1 ✓ |


## Chapter 7 (from `analysis/NUMBERS_ch07.md`)

## P1 Chapter 7 — number log

Script: `analysis/ch07_mtf_budget.py` (run 2026-12-01; output `ch07_mtf_budget.out`, data `ch07_mtf_budget.json`).
Inputs: `payload.yaml`, `aocs.yaml` (FINE_POINT 0.007°, NOMINAL 0.020°, star-tracker NEA 6″, gyro ARW
0.001 °/√s), `orbit.yaml`, `00_baseline_check.json` (H1, H2, H4), X-02, X-07, A-01, A-02.

### Assumptions introduced in this chapter

| ID | Assumption | Value | Where used |
|---|---|---|---|
| A7-1 | Shape of the A-01 aberration MTF between 0 and Nyquist | Gaussian through 0.75 at 0.5 cy/px | M1 curves, M8, M10 |
| A7-2 | Synthetic attitude history (bias 0.004°, drift 0.002°, wander 0.003° at 0.05 Hz, 3 µrad at 47 Hz, 2 µrad white) | illustrative | M7, Fig 7.3 |
| A7-3 | Synthetic edge: 5°, 100 × 40 px, 600/2044 e⁻, 25 e⁻ read noise, ¼-px bins, Hamming window | — | M8 |
| A7-4 | Stability criterion for P1-DR-06 | 0.01 °/s | M3x |

### Results

| # | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| 7-1 | Component MTFs at Nyquist: detector, smear (0.864 px), jitter, aberration | 0.637, 0.720, 0.952, 0.75 | — | E, A | Detector = 2/π ✓; smear → 1 as t → 0 ✓ |
| 7-2 | Diffraction at Nyquist 443/560/665/865 | 0.857 / 0.819 / 0.786 / 0.722 | — | E | H4 closed form vs numerical ✓ |
| 7-3 | System across / along | 0.389/0.280; 0.372/0.268; 0.357/0.257; 0.328/0.236 | — | E, A | Asserted equal to H4 ✓ |
| 7-4 | Jitter 0.10 px in angle / arcsec / ground | 6.51 µrad / 1.34″ / 3.34 m | | A | 0.1 × 65.09 µrad ✓ |
| 7-5 | Star-tracker NEA vs jitter; gyro ARW over dwell vs jitter | 29.1 µrad (4.5×); 1.12 µrad (0.17×) | | C | Scale check only |
| 7-6 | Displacement for 0.007/0.02/0.1/0.5/1.0° | 62.7/179.1/895.4/4477/8954 m; 1.88/5.36/26.81/134.08/268.17 GSD | | C | 0.007° and 0.1° equal H6 ✓ |
| 7-7 | Rate for 0.1 px in one dwell | 1.588 mrad/s = 0.0910 °/s | | C | 0.1 IFOV / t ✓ |
| 7-8 | Strip duration (2048 lines at 244 Hz); drift for 1 px | 8.39 s; 7.75 µrad/s = 4.44 × 10⁻⁴ °/s | | C | ✓ |
| 7-9 | Margin of 0.01 °/s criterion; 0.01° knowledge | 9.1; 89.5 m = 2.68 GSD | | A7-4 | ✓ |
| 7-10 | Sinusoidal jitter 0.2 px: 50 Hz / 500 Hz / 5 kHz mean MTF (range) | 0.987 (0.975–0.999) / 0.904 (0.902–0.906) / 0.904 | | C | High-frequency limit J0(0.2π) = 0.9037 ✓ |
| 7-11 | σ for jitter MTF 0.95 / 0.90 | 0.102 / 0.146 px (0.146 px = 9.51 µrad) | | C | Inverse of Gaussian MTF ✓ |
| 7-12 | Along-track spacing; ground Nyquist across / along | 28.86 m; 14.97 / 17.32 cy/km | | C | v_g/244 ✓ |
| 7-13 | Smear in along samples; MTF at along-sample Nyquist | 1.00; 0.637 | | C | t·f_line = 1 exactly ✓ |
| 7-14 | Re-allocation to along 0.30 at 865: smear, dwell, SNR | 0.462 px, 2.19 ms, 26.32 (from 39.50) | | E | sinc(0.231) = 0.915 = 0.30/0.328 ✓ |
| 7-15 | At 2.0 ms: along 865, SNR | 0.305, 24.70 | | E | Equals Ch. 6 R3 (24.7) ✓ |
| 7-16 | A-01 needed for along 0.30; along with zero jitter | 0.953; 0.248 | | E | ✓ |
| 7-17 | Synthetic indices: APE, MPE (4.1 ms), RPE (99.73 %), RPE rms, APE/RPE | 0.0079°, 0.0077°, 6.32 µrad, 2.10 µrad, 21.7 | | A7-2 | APE in µrad 137.2 ✓ |
| 7-18 | Slanted edge: truth, estimate ± σ (40 trials), bias, fitted angle | 0.328, 0.308 ± 0.021, −0.020, 4.99° | | A7-1, A7-3 | Low-frequency agreement (Fig 7.4d); fitted angle within 0.01° ✓ |
| 7-19 | Smear MTF at Nyquist for 0.5/1/2 px | 0.900 / 0.637 / 0.000 | | C | sinc ✓ |
| 7-20 | System MTF at 0.25 / 0.75 cy/px; aliased ratio | 443: 0.768/0.111 (14.4 %); 560: 0.753/0.103 (13.6 %); 665: 0.739/0.096 (13.0 %); 865: 0.712/0.083 (11.6 %) | | E, A7-1 | At 0.5 returns 7-3 ✓ |
| 7-21 | Q = λN/p | 0.23 / 0.29 / 0.34 / 0.44 | | E | H4 ✓ |


## Chapter 8 (from `analysis/NUMBERS_ch08.md`)

## P1 Chapter 8 — number log

Script: `analysis/ch08_spectral.py` (run 2026-12-01; output `ch08_spectral.out`, data `ch08_spectral.json`).
Inputs: `payload.yaml`, `mission.yaml`, manual 06 §2.1 widths, `00_baseline_check.json` (H1, H2, H3, H5),
IOCCG-13 Table 4.1, IOCCG-1 §4.1–4.2 (channels, water-vapour band 567–637 nm), tc_catalog
`PAYLOAD_SELECT_FILTER` (2 s per 90° step), `aocs.yaml` (FINE_POINT 0.007°, GPS telemetry present).

### Assumptions introduced in this chapter

| ID | Assumption | Value | Where used |
|---|---|---|---|
| A8-1 | Effective index of filter stacks | n* = 2.0 (same as Ch. 3) | S2 |
| A8-2 | Edge chief-ray angle of the near-telecentric lens | ≤ 5° | S2; proposed in EXTENSIONS_ch08 |
| A8-3 | QE at 400 nm / 950 nm for spectral integration | 0.35 / 0.12 | S3 |
| A8-4 | Filter-to-die gap; masked dead zone | 0.30 mm; 50 µm | S4; proposed in EXTENSIONS_ch08 |
| A8-5 | Registration allocations: attitude 0.08 px, resampling 0.05, lateral colour 0.05, spacing 0.1 µm, GPS altitude 50 m | — | S4 |
| A8-6 | DoLP of TOA ocean scene | 0.3 / 0.5 / 0.7 | S5 |

### Results

| # | Quantity | Value | Unit | Label | Check |
|---|---|---|---|---|---|
| 8-1 | Band edges | 433–453, 542.5–577.5, 650–680, 845–885 | nm | C | ✓ |
| 8-2 | Width ratio vs IOCCG-13; shot-limited SNR ratio | 1.33/2.33/3.00/1.00; 1.155/1.528/1.732/1.000 | | C | √ ✓ |
| 8-3 | Green band into 567–637 nm water-vapour band: manual / 20 nm width | 10.5 / 3.0 | nm | C | ✓ |
| 8-4 | Model widths 20/20/20/40: SNR pixel / 1 km | 103.8/3109, 98.3/2943, 70.6/2115, 39.5/1183 | | E | Signal × width ratio; 443/865 unchanged ✓ |
| 8-5 | Green SNR ratio (20 vs 35 nm) | 0.746 | | E | ✓ |
| 8-6 | Ltyp(560) interpolated | 32.86 (−3.1 % vs 555) | W m⁻² µm⁻¹ sr⁻¹ | C | ✓ |
| 8-7 | Marginal angle f/2.8; half field | 10.12°; 14.928° | | C | atan(1/2N) ✓; Ch. 3 ✓ |
| 8-8 | Filter shift table (chief / cone mean) | Table 8.2 | nm | A8-1 | Small-angle 5.64 vs exact 5.54 nm at 665/14.93° (Ch. 3) ✓; Ch. 3 cone means within 0.2 nm ✓ |
| 8-9 | Centre-to-edge change, CRA 5° / non-telecentric, % of width | 0.40/0.50/0.60/0.78 nm (2.0/1.4/2.0/1.9 %); 3.49/4.42/5.25/6.82 nm (17.5/12.6/17.5/17.1 %) | | A8-1, A8-2 | ✓ |
| 8-10 | dlnL/dλ (IOCCG-13 Ltyp) | −0.052 / −0.630 / −0.579 / −0.346 | %/nm | C | Sign: spectrum falls with λ ✓ |
| 8-11 | Radiance change at edge, CRA 5° / non-telecentric | +0.021/+0.316/+0.345/+0.268; +0.181/+2.784/+3.039/+2.359 | % | A | ✓ |
| 8-12 | 665 nm chief-ray shift at 10° | 2.51 | nm | A8-1 | Equals Ch. 3 P3 ✓ |
| 8-13 | OOB 0.1 % over 400–700 nm at 865 nm: ocean / cloud error | 6.43 / 1.54 | % | A8-3 | Hand: 8.90 × 0.3/40 = 6.68 % before QE weighting ✓ |
| 8-14 | Leak for 1 % error: ocean / cloud; for 0.1 % ocean | 1.55 × 10⁻⁴ / 6.49 × 10⁻⁴; 1.55 × 10⁻⁵ | of peak | A | ✓ |
| 8-15 | Absolute blocking for 1 % (×0.83) | 1.29 × 10⁻⁴ | | A | ✓ |
| 8-16 | IOCCG-13 OOB metric for 0.1 % leak | 0.744 | % of total response | C | < 1 % criterion ✓ |
| 8-17 | Mean visible Ltyp / Ltyp(865) | 8.90 | | C | ✓ |
| 8-18 | Footprint g/N; minimum spacing; adopted spacing | 107.1 µm; 157.1 µm; 30 px = 165.0 µm | | A8-4 | ✓ |
| 8-19 | Four-line span | 500.5 | µm | A8-4 | 3 × 165 + 5.5 ✓ |
| 8-20 | Band delay adjacent / extreme; in 244 Hz lines | 142.2 / 426.7 ms; 34.71 / 104.12 | | C | 30/210.9 ✓ |
| 8-21 | Earth-rotation cross-track offset per spacing / total | 64.8 m = 1.94 px / 5.83 px | | C | 455.9 × 0.1422 ✓ |
| 8-22 | Spacing for delay < 1 line at 244 Hz | 4.75 | µm | C | p × 210.9/244 ✓ |
| 8-23 | Registration RSS (GPS altitude); overlap | 0.121 px; 87.9 % | | A8-5 | Each term listed in Table 8.3 ✓ |
| 8-24 | Altitude term with TLE (1 km); RSS | 0.175 px; 0.213 px | | A | Exceeds 0.2 goal ✓ |
| 8-25 | Attitude allocation in µrad | 5.21 | µrad | A8-5 | 0.08 × 65.09 ✓ |
| 8-26 | 100 µm spacing: px, delay, offset | 18.18 px, 86.2 ms, 39.3 m (1.18 px) | | C | ✓ |
| 8-27 | Polarisation sensitivity for 0.5 % error at DoLP 0.3/0.5/0.7 | 1.67 / 1.0 / 0.71 | % | A8-6 | m·P ✓ |
| 8-28 | Filter-wheel step: ground; GSD; three steps | 14.08 km; 422; 42.25 km | | C | v_g × 2 s ✓ |


## Chapter 9 (from `analysis/NUMBERS_ch09.md`)

## NUMBERS — Chapter 9 (Ocean colour from a small satellite)

Run 2026-12-01. Scripts: `analysis/ch09_ocean_colour.py` (output `ch09_ocean_colour.out`, `.json`),
`analysis/ch09_glint.py` (output `ch09_glint.out`, `.json`), shared model `analysis/ch09_instrument.py`
(reproduces H1–H3 of `00_baseline_check.py` exactly: GSD 33.39 m, signals 11 374 / 17 946 / 8 334 / 2 044 e⁻,
SNR 103.8 / 131.7 / 88.0 / 39.5). Label key as in `NUMBERS.md`: C config, E extension, A assumption.

### Assumptions introduced in Chapter 9

| ID (chapter-local) | Assumption | Value | Used in |
|---|---|---|---|
| A9-1 | Water-leaving share of TOA radiance at 443 nm (design case; IOCCG-13 §4.10.1 "typically <10 %", §4.9 "0-15 %") | 0.10 (0.05, 0.15 sensitivity) | §9.1, WE 9.1, 9.3, §9.3.2 |
| A9-2 | Noise target on Lw(443) per product pixel | 5 % (1σ) | §9.1.1, WE 9.1 |
| A9-3 | Ångström exponent range | 0, 0.5, 1.0, 1.5 | §9.2.2, WE 9.1 |
| A9-4 | Solar irradiance band ratio from a 5772 K blackbody (total 1359 W m⁻² from the script; real spectrum differs by ~10–15 % in band ratio) | F0(443)/F0(865) = 1.727 | §9.2.2 |
| A9-5 | Aerosol share of Ltyp(865) for the bias case | 0.5 (La865 = 2.25) | §9.2.3 |
| A9-6 | Front contrast and detection threshold | 1 % TOA step at 443 nm, 3σ on the difference of two aggregates | WE 9.3 |
| A9-7 | Adjacency requirement and cloud radiance | stray ≤ 1 % of Lw(443); cloud = Lmax(443) = 664 | §9.3.2 |
| A9-8 | Wind speed; glint flag threshold | 5 m/s (10 m/s case); Lg(865) > 0.1 Ltyp(865) = 0.45 | WE 9.2 |

### Results

| Quantity | Value | Unit | Label | Script / section | Independent check |
|---|---|---|---|---|---|
| Lw(443) at fw 0.10 | 7.02 | W m⁻² µm⁻¹ sr⁻¹ | A | ocean_colour A | 0.10 × 70.2 |
| TOA SNR for 5 % Lw noise, fw 0.05 / 0.10 / 0.15 | 400 / 200 / 133 | — | A | A | 1/(0.05 fw) closed form |
| TOA accuracy for 5 % Lw accuracy, fw 0.10 | 0.50 | % | A | A | equals IOCCG-13 §4.8.4 goal |
| Direct Lw(443) noise at full resolution | 9.6 (9.63) | % | E,A | A, B | 100/(103.8 × 0.10) |
| ΔLt for 10 % change in Rrs(443) | 0.702 (1.0 %) | W m⁻² µm⁻¹ sr⁻¹ | A | P | fw × 0.1 × Ltyp |
| F0(443)/F0(865), blackbody | 1.727 | — | A | B | Planck integral 1359 W m⁻² vs solar constant ≈ 1361 |
| κ for α = 0 / 0.5 / 1.0 / 1.5 | 1.727 / 2.414 / 3.373 / 4.713 | — | A | B | (443/865)^-α × 1.727 |
| AC noise / direct noise, α = 0 / 0.5 / 1.0 / 1.5 | 0.29 / 0.41 / 0.57 / 0.79 | — | E,A | B | independent of aggregation (both ∝ n^-1/2) |
| Table 9.1 (α = 1.0): direct / AC / total, 1 px | 9.63 / 5.47 / 11.08 | % | E,A | B | √n scaling down the table |
| — 100 m (n 9) | 3.22 / 1.83 / 3.70 | % | | B | |
| — 300 m (n 81) | 1.07 / 0.61 / 1.23 | % | | B | |
| — 1 km (n 897) | 0.32 / 0.18 / 0.37 | % | | B | |
| Total / direct, α = 1.0 | 1.150 | — | | P | √(1 + 0.57²) |
| Side for 5 % total, α = 0 / 0.5 / 1.0 / 1.5 | 67 / 69 / 74 / 82 (4 / 4 / 5 / 6 px) | m | E,A | B | |
| Limiting case α = 0, F0 ratio 1: AC σ | 0.114 | W m⁻² µm⁻¹ sr⁻¹ | E | B | = NEΔL(865) of H3 |
| SNR(865) at which AC = direct (α = 1.0) | 22.4 | — | E,A | P | 43 % below 39.5; 2.0 ms value 24.7 is 1.10× it |
| Ltyp(443)/Ltyp(865) | 15.6 | — | C | P | 70.2/4.5 |
| Bias, α true 1.0 assumed 0.5 | −2.16 W, −30.7 % of Lw443 | — | A | C | symmetric case +30.7 % |
| Bias, α true 1.0 assumed 0.8 | −0.95 W, −13.5 % | — | A | C | |
| Aggregate for IOCCG SNR-spec: 443 / 560 / 665 / 865 | 322 / 254 / 379 / 507 m (n 93 / 58 / 129 / 231) | m | E | D | (spec/SNR₁)² |
| Coastal 300 m: fraction of spec, 443/560/665/865 | 0.93 / 1.18 / 0.79 / 0.59 | — | E | H3 | 933/1000 etc. |
| SNR 600 at 865 nm: n, side | 230.7, 15.19 px = 507 m; 16×16 = 534 m, SNR 632 | — | E | D, P | |
| Front detection: SNR needed, n, side | 424, 16.7, 4.09 px = 136 m | — | E,A | D | 3√2/0.01 |
| Front 0.5 % step: n, side | 66.8, 273 m | — | E,A | P | 4× pixels for half the step |
| Binning 4×4 / 5×5: side, SNR443 | 134 m 415 / 167 m 519 | — | E | D | k × SNR₁ |
| Front resolution vs 1 km | 7.3× (136 m), 6.0× (5×5) | — | | P | |
| Allowed stray radiance at 3 km | 0.0702 | W m⁻² µm⁻¹ sr⁻¹ | A | E | 0.01 × 7.02 |
| Edge-spread requirement | 1.057 × 10⁻⁴ | — | A | E | 0.0702/664 |
| 3 km in pixels / focal plane | 89.8 px / 494 µm | — | C | E, P | 3000/33.39 |
| Diffraction ESF tail at 1 / 3 / 4 km (443 nm, F/2.8) | 4.857 / 1.619 / 1.214 × 10⁻⁴ | — | E | E | asymptote 2λN/(π³d) agrees to 4 s.f.; tail(0) = 0.5000; tail·d constant (ratio 1.000) |
| Diffraction error in Lw443 at 1 / 3 / 4 km | 4.59 / 1.53 / 1.15 | % | E,A | E | tail × 664 / 7.02 |
| Tail / requirement at 3 km | 1.53 | — | | P | |
| Distance where diffraction meets 1 % | 138 px = 4.59 km | — | E,A | E | closed form inversion |
| Lmax/Ltyp at 443 | 9.46 | — | C | P | 664/70.2 |
| HawkEye: GSD ratio, n, SNR443, SNR865 at 120 m, pixel area ratio | 3.59, 12.9, 373, 142, 3.31 | — | E | F | (10/5.5)² |
| n for SNR 400 at 443 (Problem 8) | 14.85, side 129 m | — | E | P | |

### Glint (WE 9.2), `ch09_glint.py`

| Quantity | Value | Check |
|---|---|---|
| SZA at nadir, equator, equinox | 29.7° | hour angle 29.75° from noon at 10:01 |
| Glint angle at nadir = SZA (all rows) | yes (29.8 vs 29.7 at the grid point) | flat-sea specular geometry |
| Minimum glint angle in swath: equinox / June / December | 12.1° (5° S) / 12.8° (22.5° N) / 6.2° (30° S), east side | matches Chapter 2 `ch02_sun_glint.out` (12.1, 12.8, 6.2, east) |
| Mean flagged fraction of swath, W = 5 m/s, equinox / June / Dec | 37.1 / 41.2 / 54.1 % | latitude-band mean over sun-gate-OK rows, 70° S–70° N |
| Same, W = 10 m/s | 62.5 / 69.4 / 73.6 % | rougher sea spreads glint |
| Max Lg(865)/Ltyp(865), W = 5 | 9.01 (June) – 12.32 (Dec) | |
| Equator equinox: min glint angle, flagged | 13.1° at east edge, 85 % | |


## Chapter 10 (from `analysis/NUMBERS_ch10.md`)

## NUMBERS — Chapter 10 (Calibration)

Run 2026-12-01. Script `analysis/ch10_calibration.py` (output `ch10_calibration.out`, `.json`), using the
shared model `ch09_instrument.py` (H1–H3 reproduced exactly). Label key: C config, E extension, A assumption.

### Assumptions introduced in Chapter 10

| ID | Assumption | Value | Used in |
|---|---|---|---|
| A10-1 | Dark-signal doubling temperature (simulator comment "6-8 K"; same as Chapter 5 D4) | 7 K | §10.3.1 |
| A10-2 | Lamp level for flat field | 0.5 × full well = 20 000 e⁻ | §10.3.2 |
| A10-3 | Desert TOA reflectance; solar zenith | 0.40 flat; 30° and 45° | WE 10.4 |
| A10-4 | Per-view lunar repeatability | 0.5, 1.0, 2.0 % | §10.5.1 |
| A10-5 | Pre-flight component uncertainties (Table in WE 10.6) | 1.5/0.5/0.3/0.5/0.3/0.4/0.3/0.1 % | WE 10.6 |
| A10-6 | Per-match-up vicarious uncertainty; valid match-up probability | 3 %, 5 %; 0.30 | WE 10.5 |
| A10-7 | Moon mean radius and distance | 1737.4 km; 384 400 km | WE 10.2 |

### Results

| Quantity | Value | Unit | Label | Section | Independent check |
|---|---|---|---|---|---|
| Signal at Ltyp, 443/560/665/865 | 11 374 / 17 946 / 8 334 / 2 044 e⁻ = 1165 / 1838 / 853 / 209 DN | — | E | A | H3; ÷ 9.77 e⁻/DN |
| Radiance per DN | 0.0603 / 0.0184 / 0.0187 / 0.0215 | W m⁻² µm⁻¹ sr⁻¹ | E | A | Ltyp/DN |
| Saturation radiance | 246.9 / 75.6 / 76.8 / 88.1 | W m⁻² µm⁻¹ sr⁻¹ | E | A | Ltyp × FW/S |
| Saturation / Ltyp | 3.52 / 2.23 / 4.80 / 19.57 | — | E | A | |
| Saturation / Lhigh (IOCCG-13) | 2.44 / 1.45 / 2.02 / 5.50 | — | E | A | all > 1: meets §4.8.1 |
| Dark signal per line, −15 °C | 0.82 e⁻ (0.084 DN) | — | E | B, CHK | 200 × 4.098 ms |
| Dark at +5 K edge / uncooled +11.5 °C | 1.34 e⁻ / 11.3 e⁻ (shot 3.36 e⁻) | — | E,A | B | 2^(ΔT/7) |
| Dark slope | 10.4 | % per K | A | B | 2^(1/7) − 1 |
| Dark-sample noise | 25.17 e⁻ = 2.58 DN | — | E | B | ≈ read noise (shot 0.9 e⁻ = 3.6 %, Chapter 5) |
| Lines for 1 e⁻ DSNU knowledge | 634 | — | E | B | σ²/1² |
| Lines per 15 s phase at 244 Hz | 3660 | — | C | B | 15 × 244 |
| DSNU knowledge after 15 s | 0.416 e⁻ (0.043 DN) | — | E | B | 25.17/√3660 |
| COM-011 std limit 10 DN | 97.7 e⁻; 3.88 × expected; 3.91 × read noise | — | C,E | B, CHK | |
| Relative uncertainty of a std from 2048 lines | 1.56 % | — | | B | 1/√(2(n−1)) |
| Lamp: relative noise per line | 0.718 % | — | E,A | C | √(S+σr²+σq²)/S |
| Lines for 0.1 % / 0.02 % | 51.6 / 1290 | — | | C | |
| Flat-field knowledge after 15 s | 0.0119 % | — | | C | |
| Desert radiance (sza 30): 443/560/665/865 | 189.0 / 191.2 / 165.5 / 109.4 (2.69 / 5.64 / 10.34 / 24.31 Ltyp) | W m⁻² µm⁻¹ sr⁻¹ | A | D | ρF0μ/π |
| Fill at 1 / 2 / 4 ms, 443 | 0.19 / 0.37 / 0.75 | — | | D | linear in t |
| — 560 | 0.62 / 1.23 / 2.47 | — | | D | |
| — 665 | 0.53 / 1.05 / 2.10 | — | | D | |
| — 865 | 0.30 / 0.61 / 1.21 | — | | D | |
| t for 90 % fill (sza 30): 443/560/665/865 | 4.82 / 1.46 / 1.71 / 2.97 | ms | | D | |
| sza 45, 4 ms fills 560/665/865 | 2.02 / 1.72 / 0.99 | — | | D | |
| ND transmittance for 4 ms (560, sza 30) | 0.364 | — | | D | 0.9/2.47 |
| Proposed set 0.35/0.7/1.4 ms: max / min fill | 0.864 / 0.065 | — | | D | |
| Ocean TOA reflectance at 443 (Ltyp, sza 30, blackbody F0) | 0.149 | — | A | CHK | sanity for desert/ocean ratio |
| Moon angular diameter | 0.518° (9.04 mrad); range 0.509–0.527° | — | | E | 139 × 65.09 µrad |
| Moon pixels across / on disc | 139 / 15 149 | — | | E | π/4 × 139² |
| Moon fraction of line | 1.7 % | — | | CHK | 139/8192 |
| Scan rate for square sampling; crossing time | 0.910° s⁻¹; 0.57 s | — | C | E | IFOV × 244 Hz |
| Band-line offset in time on the Moon | 0.123 s | — | E (Ch. 8 spacing 30 px) | E | 30/244 |
| Months to 2σ detection of 0.5 %/yr, σ1 = 0.5/1/2 % | 20 / 31 / 49 | — | A | F | OLS slope variance |
| Slope σ after 3 yr | 0.096 / 0.193 / 0.385 | % per yr | A | F | |
| Pre-flight RSS | 1.79 % (without sphere 0.97 %) | — | A | G | between 1.5 (largest) and 3.9 (sum) |
| Vicarious N for 0.5 %: σ1 3 / 5 % | 36 / 100 | — | A | G | (σ1/0.5)² |
| Match-ups per year, one site | 11.7 | — | C(H5),A | G | 365.25/9.39 × 0.3 |
| Years, one site: 3 / 5 % | 3.1 / 8.6 (4 sites: 0.8 / 2.1) | yr | A | G | |
| Gain uncertainty after 3 yr, one site: 3 / 5 % | 0.51 / 0.85 | % | A | G | |


## Chapter 11 (from `analysis/NUMBERS_ch11.md`)

## NUMBERS — Chapter 11 (The payload data chain and compression)

Run 2026-12-01. Script `analysis/ch11_data_chain.py` (output `ch11_data_chain.out`, `.json`; random seed
20261201, so the synthetic-scene results are reproducible), shared model `ch09_instrument.py`.
Label key: C config, E extension, A assumption.

### Assumptions introduced in Chapter 11

| ID | Assumption | Value | Used in |
|---|---|---|---|
| A11-1 | SpaceWire data character 10 bits per 8 data bits (ECSS-E-ST-50-12) | 10/8 | §11.1.2 |
| A11-2 | Synthetic scenes (structure amplitudes, land texture and spectrum, 60 % cloud at 0.8–1.0 Lmax) | see script | WE 11.1 |
| A11-3 | Simplified CCSDS 121 coder: J = 16, k = 0..10 + no-compression, 4-bit ID (no zero-block or second-extension) | — | WE 11.1 |
| A11-4 | 3-D predictor: mean(W, N) minus scaled previous-band error where it lowers variance | — | WE 11.1 |
| A11-5 | Packet data field 1024 octets; secondary header 10; CFDP IDs and sequence number 2 octets each; offset 4 | — | WE 11.2 |
| A11-6 | Aggregates stored at 16 bits | — | Table 11.1 |
| A11-7 | Daily contact 5.6 h (O1 Ch. 8); 42.5 passes ≥ 10° (O1 NUMBER_LOG); standard day 8 dumps (O1 Ch. 8) | — | WE 11.3 |

### Results

| Quantity | Value | Unit | Label | Section | Independent check |
|---|---|---|---|---|---|
| Pixel rate per band / total | 1.999 / 7.995 | Mpx s⁻¹ | C | A | 8192 × 244; Chapter 5 D8 (1.9988 / 7.9954 MHz) |
| Raw rate at 244 Hz / matched / 16-bit words | 95.9 / 82.9 / 127.9 | Mbit s⁻¹ | C | A | H2; config 96 |
| Focal-plane to HIGH ratio | 750 | — | C | A | 95.94e6/128e3 = 749.6 |
| SpaceWire rate needed, packed / 16-bit | 119.9 / 159.9 | Mbit s⁻¹ | C,A | A | × 10/8 |
| Bytes per 4-band line | 49 152 | B | C | A | 8192 × 4 × 1.5 |
| Raw 2048-line frame | 100.66 | MB | C | A | H2; payload.yaml comment 100.7 MB |
| Readout time of 4 MiB at 95.9 Mbit/s | 0.350 | s | C | A | payload.yaml comment "~0.33 s" (at 96 Mbit/s, MB vs MiB) |
| Raw frames in 20 000 MB store / courseware images | 199 (198.7) / 5000 | — | C | B | |
| Frame / 4 MiB | 24.0 | — | C | P | H2 |
| 4 MiB as full-res lines / strip | 85.3 / 2.46 km | — | C | D | |
| 4 MiB as square crop | 836 px, 27.9 km | — | C | D | |
| 4 MiB as 300 m aggregate (9×9, 16 bit) | 910 px, 7280 B/line, 576 lines × 260 m = 150 km × 273 km | — | C,A | D | |
| 4 MiB as 1 km aggregate (30×30, 16 bit) | 273 px, 2184 B/line, 1920 lines × 866 m = 1663 km × 273 km | — | C,A | D | |
| Noise in DN at Ltyp, 443/560/665/865 | 11.22 / 13.95 / 9.69 / 5.29 | DN | E | C gauss | Chapter 6 model ÷ 9.77 |
| Read noise | 2.56 | DN | E | C | 25/9.77 |
| Open ocean: unit-delay H / Rice bits / 3-D H | 5.79 / 6.10 / 5.58 bits (ratios 2.07 / 1.97 / 2.15) | — | E,A | C | Gaussian closed form per band 6.04/6.35/5.82/4.95 = simulated to 0.01 bit |
| Ocean front | identical to open ocean (5.79 / 6.10 / 5.58) | — | | C | 1 % step ≪ noise |
| Coast and land | 7.68 / 7.69 / 7.22 bits (1.56 / 1.56 / 1.66) | — | | C | |
| Broken cloud | 3.29 / 4.19 / 3.50 bits (3.64 / 2.87 / 3.43); 60 % saturated | — | | C | |
| Rice overhead over entropy, ocean / cloud | 0.31 / 0.90 | bits | | C | |
| Near-lossless (north DPCM), ocean, m = 0/1/2/4/8: H | 5.92 / 4.34 / 3.61 / 2.80 / 1.98 bits | — | | C | Δ ≈ log2(2m+1) |
| — ratio | 2.03 / 2.76 / 3.32 / 4.29 / 6.06 | — | | C | |
| — rmse error | 0 / 0.82 / 1.41 / 2.58 / 4.88 DN; max error = m | — | | C | discrete uniform on {−m..m}: √(m(m+1)/3) = 0.816 / 1.414 / 2.582 / 4.899 |
| Coast m = 1 / 8 ratio | 1.89 / 3.04 | — | | C | |
| Cloud m = 1 / 8 ratio | 4.62 / 9.46 | — | | C | |
| SNR loss, m = 1: 443 / 865 | 0.26 / 1.17 | % | | P | quadrature with noise |
| SNR loss, m = 2: 443 / 865 | 0.79 / 3.39 | % | | P | |
| SNR loss, m = 8: 443 / 865 | 8.3 / 26.5 | % | | P | |
| Half read noise; m=1 gain over m=0 | 1.28 DN; 1.36 | — | | P | 2.76/2.03 |
| Simulator ocean ratio model | 3.5 | — | C | P | 4.0 − 2.5 × 0.2 (payload_basic.py) |
| 25 MB product: user bytes/packet, packets, link bytes | 1000, 25 000, 25.75 MB | — | A | F, P | |
| Overhead | 3.00 % | — | A | F | 30/1000 |
| Channel time: no headers / with packets / planned (0.8) | 1562.5 / 1609 / 1953 s | — | C,A | F, P | |
| Packet share of planner allowance | 12 % (46.5 of 390.6 s) | — | | P | |
| Capacity: standard day / every 10° pass / all contact | 33.6 / 178.3 / 258.0 MB/day | — | C (O1) | E | 5.6 h × 3600 × 128 kbit/s × 0.8 / 8 |
| Raw strips/day | 0.33 / 1.77 / 2.56 | — | | E | |
| Strips/day lossless (2.15) | 0.68 / 3.63 / 5.25 | — | | E | |
| Strips/day near-lossless m = 1 (2.76) | 0.92 / 4.90 / 7.09 | — | | E | |
| Raw frame dump time | 2.18 | h | C | E | H2 |
| One frame per orbit, generated | 1534 MB/day; 5.9 × upper bound; fills store in 13.0 d | — | C | E, P | |
| 4 MiB 300 m scenes per day (every 10° pass) | 42.5 | — | | P | |
| WE 11.4 mix: 20 agg / 10 crop / 12.5 rest | 83.9 / 41.9 / 52.4 MB = 178.3 MB; raw m=1 strip 36.4 MB; track 2993 km | — | | P | sums to capacity |
| Standard day share of mix | 0.188 | — | | P | 8/42.5 |
| Along-track motion per ms of time error | 7.04 m = 0.211 px | — | C | P | v_g × 1 ms |
| 1000 agg lines at 300 m: 16 / 12 bit | 7.28 / 5.46 MB | — | | P | |


## Chapter 12 (from `analysis/NUMBERS_ch12.md`)

## P1 Ch. 12 — Numbers

Run 2026-12-01. Scripts in `analysis/`: `ch12_thermal_interface.py`, `ch12_defocus.py`, `ch12_contamination.py`,
`ch12_baffle.py`, `ch12_structure.py` (uses `tools/testlevels`), `ch12_problems.py`. Each writes a JSON of the same
name. Inputs from `sim/configs/eosat1/` (working tree 2026-12-01). C = config, E = extension, A = assumption.

### T — Focal-plane thermal interface (`ch12_thermal_interface.py`)

| ID | Quantity | Value | Inputs | Independent check |
|---|---|---|---|---|
| T1.1 | Lift / floor / margin, sink +12 °C idle | 32.35 K / −20.35 °C / +5.35 K | C: tcs.yaml (15 W, 0.23, UA 100/120) | residual of heat balance < 1e-14 W; equals tcs.yaml comment |
| T1.2 | Same, sink +12 °C imaging (2 W) | 31.24 K / −19.24 °C / +4.24 K | C | as T1.1 |
| T1.3 | Same, sink +20 °C idle | 32.83 K / −12.83 °C / −2.17 K | C | as T1.1 |
| T1.4 | S2 sinks +10.9 / +16.5 / +37.9 °C, imaging: floor | −20.28 / −15.01 / +5.14 °C | C; sinks from S2 NUMBERS_ch08 I3–I5 | S2 I6 quotes −16.1 and +5.3 at its own sinks |
| T1.5 | Sink at which −15 °C holds, idle / imaging | +17.69 / +16.51 °C | C | bisection; floor at that sink = −15.00 |
| T1.6 | Lift cost of imaging load at +12 °C | 1.11 K | C | COM-011 text "about 1.1 K" |
| T2.1 | COP required, 27 K lift; parasitic heat | 1.50; 22.5 W | C | tcs.yaml comment 1.50 / 22.5 W |
| T2.2 | Carnot COP; fraction of Carnot | 9.561; 0.1569 | C | tcs.yaml comment 9.56 / 15.7 % |
| T2.3 | TEC optimum COP, ZT 0.73 | 0.870 | ZT from tcs_basic docstring | limit ZT→∞: ratio to Carnot 0.998; tcs_basic quotes 0.88 (rounding of Tm convention) |
| T3.1 | Cold-stage radiation, exact / linearised | 0.0148 / 0.0147 W | A: A 2.4e-3 m², ε 0.05 | two routes agree < 1 % |
| T3.2 | Posts / flex / bottom-up G | 6.1e-4 / 1.12e-3 / 2.28e-3 W/K | A: 3 G10 posts, 40 Cu traces | dimensional k A / L |
| T3.3 | Design G; ratio to bottom-up | 0.05 W/K; 21.9 | A (same as S2 C3) | — |
| T3.4 | Heat to pump, imaging; Stirling input; TEC input; with 80 % driver | 3.35 W; 1.52 W; 3.85 W; 4.81 W | A, C | input × COP = heat |
| T3.5 | 15 W over TEC need; UA config / design | 3.1; 16.7 | — | — |
| T4 | Chain at setpoint: bracket / finger / die; ready band | −15.0 / −15.5 / −15.0 °C; −16 … −10 °C | C: fpa_envelope | manual 06 §3.1 |
| T5 | Dark per 4.098 ms line at −15 / −10 / −3 / +11.5 °C | 0.82 / 1.34 / 2.69 / 11.30 e⁻ | E: X-04; A: Td = 7 K (as ch05) | shot/read 0.036 … 0.134; ch10 B gives 0.82 and 11.30 e⁻ |
| T5.1 | d(dark)/dT at −15 °C; offset change for +5 K at −15 / +11.5 °C; slope ratio | 19.8 e⁻/s/K; 0.53 / 7.24 e⁻; 13.8 | as T5 | — |

### D — Thermal defocus (`ch12_defocus.py`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| D0 | Depth of focus ±2λN² | 6.95 / 8.78 / 10.43 / 13.56 µm | E: N 2.8 | H4 (6.9 … 13.6) |
| D1 | Fixed RSS (focus set 1.74, launch 2.0, flatness 3.0, curvature 2.0 µm) | 4.47 µm | A except focus set (DoF/4) | recombined with remainder = 6.946 µm |
| D1.1 | Thermal remainder | 5.31 µm | — | — |
| D2 | Defocus per K, Al / Ti / Invar (κ = 3.812 ppm/K from the Ch. 4 singlet) | +1.672 / +0.405 / −0.212 µm/K | A: CTE 23.6/8.6/1.3 ppm/K; n 1.517, α_g 7.1, dn/dT 1.7 ppm/K (Ch. 4 WE 4.4) | matched barrel → 0; Ch. 4 gives 1.67 / 0.40 µm/K |
| D2.1 | Defocus at ±13.5 K; allowed half-range | 22.57 / 5.46 / 2.87 µm; 3.2 / 13.1 / 25.0 K | S2 imager range +10.9…+37.9 °C | κ = 0, 3 and 6 sensitivity in JSON |
| D4 | Ch. 4 allocation (half DoF); Ti allowed half-range with it; Ti residual | 3.473 µm; 8.6 K; 4.79 ppm/K | — | Ch. 4 WE 4.4 ±8.6 K |
| D3 | Max residual coefficient \|α_b − κ\| | 4.66 ppm/K | — | independent of κ |

### K — Contamination (`ch12_contamination.py`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| K1 | Film for 1 % loss at 443 nm; areal mass | 35.4 nm; 3543 ng/cm² | A: k 0.01, ρ 1 g/cm³ | first order 0.01005 = −ln 0.99 |
| K1.1 | Same film at 560 / 665 / 865 nm | 0.792 / 0.667 / 0.513 % | — | ∝ 1/λ |
| K2 | 2 % over two surfaces: per surface; SNR443 103.8 → 102.7 | 1.005 %, 35.6 nm; −1.06 % | H3 signal 11 374 e⁻ | shot limit −1.01 % |
| K3 | Particulate PAC for 1 % | 10 000 ppm | geometric | — |

### B — Baffle (`ch12_baffle.py`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| B1 | Front element diameter | 56.3 mm | E: D 30.2 mm; entrance pupil 49.0 mm behind group 1 (ch03_first_order.json) | = Ch. 3 ray-traced clear aperture 56.3 mm |
| B2 | Earth disc radius from 513 km; with 100 km atmosphere | 67.74°; 70.05° | C: orbit.yaml | — |
| B3 | Baffle length at 30 / 45 / 60 / 67.74° | 181.2 / 76.8 / 38.4 / 25.9 mm (apertures 152.9 / 97.2 / 76.8 / 70.1 mm) | — | ray sampling lit at 0.99 L, dark at 1.01 L |
| B4 | Sun angle during 14.928° roll; baffle; aperture; exclusion of 25 mm baffle | 52.81°; 53.6 mm; 84.9 mm; 68.3° | C: planner.yaml | — |

### S — Structure (`ch12_structure.py`, `tools/testlevels`)

| ID | Quantity | Value | Inputs | Check |
|---|---|---|---|---|
| S1 | MPE; protoflight (GEVS +3 dB, workmanship envelope) | 5.57; 8.19 grms, 60 s | SPX RPUG v11 via testlevels example | series baseline 8.19 |
| S2 | Miles / exact SDOF / 3σ / load at 100, 200, 300 Hz (Q 10) | 7.93/7.84/23.8 g/257 N; 11.21/11.20/33.6/363; 13.73/13.74/41.2/444 | C: 1.1 kg; A: Q 10 | Miles vs exact ≤ 1.2 % |
| S2.1 | Quasi-static lateral load | 183 N | baseline 17 g | — |
| S3 | IFOV; 0.25 IFOV; allowable differential (80 mm base) | 65.09; 16.27 µrad; 1.302 µm | A: base 80 mm, feet 20 mm | — |
| S3.1 | Allowed foot ΔT Al / Ti; tilt per K | 2.8 / 7.6 K; 5.9 / 2.15 µrad/K | A: CTE | — |

### P — Problems (`ch12_problems.py`)

P12.1 (a) 3.35 W, COP 0.223, 2.34 % Carnot; (b) 24.5 W, 1.633, 17.08 %. P12.2 181.2 mm, 152.9 mm, does not fit.
P12.3 35.4 nm / 3543 ng cm⁻²; 118.1 nm / 11 810. P12.4 r ≤ 0.5007, f_n ≥ 199.7 Hz (transmissibility 1.3333).
P12.6 21.4 / 9.9; uncooled shot 4.18 / 2.85 e⁻. P12.7 5.66 / 4.03 µm / 3.53 ppm/K. P12.8 11.4 K.


## Chapter 13 (from `analysis/NUMBERS_ch13.md`)

## P1 Ch. 13 — Numbers

Run 2026-12-01. Scripts: `ch13_test_uncertainty.py` (uses `tools/testlevels`), `ch13_ptc_plan.py`, `ch13_problems.py`.

| ID | Quantity | Value | Inputs | Independent check |
|---|---|---|---|---|
| U1.1 | Nyquist; normalised frequency 443 / 865 nm | 90.91 cy/mm; 0.1128 / 0.2202 | C: 5.5 µm; E: N 2.8 | — |
| U1.2 | Diffraction MTF at Nyquist, numerical overlap vs closed form | 0.8568 / 0.8567 (443); 0.7220 / 0.7219 (865) | — | agree to 1e-4 (H4) |
| U1.3 | W020 at ±2λN²; MTF at DoF edge; ratio to in-focus | 0.250 waves; 0.8157 / 0.6243; 0.952 / 0.865 | — | quarter-wave by construction |
| U2 | Through-focus fit, 9 positions ±12 µm, σ_M 0.005: σ_focus; bias; requirement | 0.301 µm; −0.024 µm; 1.74 µm | A: σ_M; A-01 0.75; detector 2/π | doubling σ_M → 0.626 µm (×2.08, P13.7) |
| U2.1 | Peak system MTF; drop across DoF | 0.4091; 0.0196 | — | — |
| U2.2 | Shift detectable at 2σ (two determinations) | 0.85 µm | — | 2√2 × 0.301 |
| U3 | Collimator f for 50 µm slit; angular Nyquist | 768.2 mm; 7681.8 cy/rad | — | f w / p |
| U3.1 | Collimator MTF (D 100 mm) diffraction / with λ/20 rms, 443 and 865 nm | 0.9567 / 0.9543; 0.9155 / 0.9073 | A: D_c, WFE | infinite-aperture limit → 1 |
| U4 | Bench requirement = PLR-08 0.2 / (smear 0.7199 × jitter 0.9518); example measured 0.373 → UUT 0.3909 ± 2.24 % (0.0087); acceptance limit (k 2) | 0.2919; 0.3049 | ch07_mtf_budget.json; A: σ 2 %, 1 % | H4 across-track 0.389 |
| U4.1 | Probability of accepting an item at the limit, k = 2 | 2.28 % | normal tail | — |
| U5 | Sphere stability for 0.5 % linearity, TUR 4 | 0.125 % | — | — |
| U6 | TVAC GEVS: acceptance / protoflight / qualification | +5.9…+42.9 / +0.9…+47.9 / −4.1…+52.9 °C | S2 predicted +10.9…+37.9 °C as AFT | ECSS route: protoflight +0.9…+47.9 °C; inside −10…+50 °C rating |
| U6.1 | Defocus at PF extremes, Invar / Ti / Al | ±4.98 / ±9.52 / ±39.29 µm | ch12_defocus.json D2 | — |
| P1 | PTC plan: images; MB per image; total; time | 200; 3.15 MB; 629.1 MB; 25.0 min | EMVA1288-L §6.5; A: 64 lines, 30 s settle | — |
| P2 | Variance precision full block (524 288 px); 8192 px analytic / MC | 0.00195; 0.01563 / 0.01592 | — | agree 2 % |
| P2.1 | K true / MC; per-run scatter (8192 px); scaled to block; bias | 0.1024 / 0.10236; 0.579 %; 0.0724 %; −0.039 % | X-04, 12 bit | unbiased within scatter |

Problems (`ch13_problems.py`): P13.1 768.2 / 1536.4 mm; P13.3 (measured 0.275) UUT 0.3031, limit 0.3049, fails guarded, passes unguarded;
P13.5 0.125 %; P13.6 80 001 px, 10 lines; P13.7 0.626 µm; P13.8 0.85 µm; P13.2 plateaus as U6.


## Chapter 14 (from `analysis/NUMBERS_ch14.md`)

## P1 Ch. 14 — Numbers

Run 2026-12-01. Scripts: `ch14_onorbit_snr.py`, `ch14_geolocation.py`, `ch14_constraints.py`, `ch14_problems.py`.

| ID | Quantity | Value | Inputs | Independent check |
|---|---|---|---|---|
| G1 | Ground displacement: 0.05° gate / 0.10° misalignment / 0.007° / 0.5° | 447.7 m (13.41 GSD) / 895.4 m (26.81) / 62.7 m (1.88) / 4476.9 m (134.08) | C: 513 km, aocs.yaml; A: 0.10° | small angle vs tangent ≤ 0.1 m |
| G2 | Per-image error (pointing, GCP 0.3 px, orbit 10 m) | 64.3 m | A: GCP, orbit | — |
| G2.1 | Residual bias N = 5 / 10 / 20 / 40 | 28.7 / 20.3 / 14.4 / 10.2 m | — | MC 28.5 / 19.9 / 14.3 / 10.2 |
| G3 | Budget (20 images): pointing 62.7, orbit 10.0, time 7.0, thermo-elastic 8.3, bias 14.4 m; RSS | 66.0 m, 1.98 GSD; pointing 90.2 % of variance | A: 1 ms time tag; ch12 S3 | ≈ H6 62.7 m when one term dominates |
| S | Model SNR at 2.0 ms 443/560/665/865 | 70.6 / 90.4 / 59.3 / 24.7 | H3 signal × 2/4.098; X-04 | = H3 2.0 ms values |
| S.1 | E1 / E2 / E3 medians | 68.9/70.5/70.2; 87.6/90.7/90.9; 58.4/59.3/59.5; 24.6/24.7/24.7 | A: texture 0.5 %, 6 px; gradient 2 % | no-scene limit 443: E1 70.9, E2 70.6 |
| S.2 | E1 / E2 bias | −2.4/−0.2; −3.0/+0.3; −1.5/0.0; −0.2/0.0 % | — | — |
| S.3 | 9×9 aggregate measured / √81 law; ratio | 302.7/635.3 (0.477); 326.0/813.3 (0.401); 294.8/533.9 (0.552); 190.3/222.3 (0.856) | — | — |
| S.4 | Relative uncertainty of one 16×16 window estimate | 4.57 % | — | √(1/(2·239)) |
| C1 | Orbit period; thermal limit fraction; power duty minutes | 94.49 min; 0.318; 72.8 min | C: TLE, manual 06 | 1440/15.24 |
| C1.1 | Capture duration; strip | 8.39 s; 59.1 km | C: 2048 lines, 244 Hz | H2 59.1 km |
| C1.2 | Cooler energy per 660 s activity at 15 W / 4.81 W; battery share | 2.75 / 0.88 Wh; 2.75 % | C: activity_types.yaml; ch12 T3 | — |
| C1.3 | 4 MiB dump with 0.8 allowance; fraction of 445 s pass | 327.7 s; 0.74 | C: ttc.yaml; manual 06 §8 | O1 327.7 s |
| C2 | Card active times (estimates) COM-009/010/012/011; total | 25/50/40/75 min; 3.17 h | A: from cards' timed steps | — |
| C3 | Slope σ, 1 % per view, monthly: 1 / 2 / 3 yr | 1.003 / 0.354 / 0.193 %/yr | — | MC 0.993 / 0.354 / 0.193; Ch. 10 §10.5.1 0.193 |
| C3.1 | Months to detect 0.5 %/yr at 2σ; views per year for it in 1 yr | 31; 193 | — | Ch. 10: 31 months |

Problems (`ch14_problems.py`): P14.1 1343.1 m, 40 px; P14.2 −3.0 / +0.3 %, 0.401; P14.4 −16…−10 °C, −3 °C, 60 s,
−22.5 °C; P14.5 1.003 %/yr, 31 months; P14.6 28.7 m, 70.5 m, 2.11 GSD; P14.7 2 activities, 22.0 min; P14.8 27.5 / 8.8 Wh.

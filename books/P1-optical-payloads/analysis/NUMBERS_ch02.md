# P1 Chapter 2 — Numbers (geometry, revisit, illumination, geolocation)

Every computed number quoted in Chapter 2, produced by the scripts named below (run 2026-12-01,
working tree of that date; outputs in the `.out` and `.json` files beside each script). Each table is the
script's own printed output, pasted unchanged. Labels: **C** calculated from config values; **E** depends on
an EXTENSION in `EOSAT1_EXTENSIONS.md`; **A** depends on an ASSUMPTION stated below. The editor merges this
file into `NUMBERS.md`.

## Script `ch02_geometry.py` (C, A)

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

## Script `ch02_revisit.py` (C)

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

## Script `ch02_sun_glint.py` (C, A)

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

# P1 Chapter 1 — Numbers (requirements, comparators, flow-down)

Every computed number quoted in Chapter 1, produced by the scripts named below (run 2026-12-01,
working tree of that date; outputs in the `.out` and `.json` files beside each script). Each table is the
script's own printed output, pasted unchanged. Labels: **C** calculated from config values; **E** depends on
an EXTENSION in `EOSAT1_EXTENSIONS.md`; **A** depends on an ASSUMPTION stated below. The editor merges this
file into `NUMBERS.md`.

## Script `ch01_requirements.py` (C, E)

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

## Independent checks

1. N × GSD equals the flat-Earth swath 2h·tan(atan(Np/2f)) to the last digit (273.535 km), because
   tan(atan x) = x; the spherical swath (274.3 km) agrees with NUMBERS.md H1 by a separate law-of-sines route.
2. TriScape100: GSD and FOV recomputed from the published optics (4.74 m, 2.23°) agree with the published
   4.75 m and 2.22° to rounding; implied pixels across (4084) agree with the 4096 px sensor to 0.3 %.
3. OLI: 14 × 494 = 6916 detectors per band exceeds the 6167 implied by 185 km / 30 m, consistent with the
   overlapping FPMs described in KNIGHT2014.
4. Raw rate at 244 Hz reproduces `payload.yaml data_rate_mbps: 96`.
5. Dimensional: rate limit (rad/s) = px × rad/px ÷ s.

## SpaceCDF first-cut sizing (Ch. 1 WE 1.2 and Ch. 3 §3.1)

`size_optical_imager(gsd_m=33.39, altitude_km=513, pixel_size_um=5.5, swath_pixels=8192, f_number=8)`
returns aperture 10.56 mm, swath 280.2 km, data rate 1920 Mbit/s, mass 2.02 kg, power 6.07 W. The swath uses
the full angle Np/f inside tan(·/2) (overstates by 2.4 %), and the data rate assumes a fixed 40 MHz detector
read rate rather than the velocity-matched line rate (20× the 95.9 Mbit/s the configured line rate gives). Finding P1-DR-02.

## Assumptions

None beyond A-02 and X-02. The HawkEye 200 km figure is the published scene width, used as its swath.

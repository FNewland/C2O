# EOSAT-1 optical payload budget (all four budgets, with the REQ-MIS-001 ground sample distance)

Instrument: EOSAT-1 four-band ocean-colour pushbroom (P1 Optical Payloads baseline)

## Imaging geometry and along-track sampling

| Quantity | Value | Unit |
|---|---|---|
| IFOV | 65.09 | urad |
| GSD at nadir | 33.39 | m |
| Full FOV | 29.856 | deg |
| Swath, flat Earth | 273.5 | km |
| Swath, spherical Earth | 274.3 | km |
| Edge sample cross / along track | 36.1 / 34.7 | m |
| Ground speed | 7.0423 | km/s |
| Velocity-matched line rate | 210.9 | Hz |
| Configured line rate | 244 | Hz |
| Along-track oversampling | 1.157 | - |
| Smear during the integration time | 0.864 | px |

## Geometry against altitude (spherical Earth at the swath edge)

| Altitude (km) | GSD (m) | Swath flat (km) | Swath spherical (km) | Edge sample cross-track (m) | Edge sample along-track (m) |
|---|---|---|---|---|---|
| 503 | 32.74 | 268.2 | 269.0 | 35.4 | 34.0 |
| 513 | 33.39 | 273.5 | 274.3 | 36.1 | 34.7 |
| 530 | 34.50 | 282.6 | 283.5 | 37.3 | 35.8 |

## Geolocation error at nadir

| Pointing error (deg) | Ground displacement (m) | In GSD | In IFOV |
|---|---|---|---|
| 0.007 | 62.7 | 1.88 | 1.88 |

## Signal and SNR per band

| Band | Level | Radiance (W m-2 um-1 sr-1) | Signal (e-) | SNR full resolution | SNR 300 m | SNR 1000 m | NEdL (W m-2 um-1 sr-1) | Well fill |
|---|---|---|---|---|---|---|---|---|
| 443 | typ | 70.2 | 11374 | 103.8 | 933 | 3109 | 0.676 | 0.28 |
| 560 | typ | 33.9 | 17946 | 131.7 | 1183 | 3943 | 0.257 | 0.45 |
| 665 | typ | 16 | 8334 | 88.0 | 791 | 2636 | 0.182 | 0.21 |
| 865 | typ | 4.5 | 2044 | 39.5 | 355 | 1183 | 0.114 | 0.05 |

## MTF budget per band

| Band | Frequency (cy/px) | Diffraction | Diffraction (numerical) | Detector | Smear | Jitter | Aberration (allocation) | System across track | System along track |
|---|---|---|---|---|---|---|---|---|---|
| 443 | 0.5 | 0.8567 | 0.8568 | 0.637 | 0.720 | 0.952 | 0.750 | 0.389 | 0.280 |
| 560 | 0.5 | 0.8191 | 0.8192 | 0.637 | 0.720 | 0.952 | 0.750 | 0.372 | 0.268 |
| 665 | 0.5 | 0.7855 | 0.7855 | 0.637 | 0.720 | 0.952 | 0.750 | 0.357 | 0.257 |
| 865 | 0.5 | 0.7219 | 0.7220 | 0.637 | 0.720 | 0.952 | 0.750 | 0.328 | 0.236 |

## Data rate and volume

| Quantity | Value |
|---|---|
| Bytes per line (all bands) | 49152 |
| Bands | 4 |
| Raw rate at the configured line rate (Mbit/s) | 95.9447 |
| Raw rate at the matched line rate (Mbit/s) | 82.9322 |
| Raw frame (MB) | 100.663 |
| Lines per frame | 2048 |
| Frame read-out time (s) | 8.39344 |
| Stored image size (MB) | 4.1943 |
| Lines in one stored image | 85.3333 |
| Strip length of one stored image (km) | 2.46288 |
| Stored-image read-out time (s) | 0.349727 |
| Raw frame / stored image | 24 |
| Downlink rate (bit/s) | 128000 |
| Downlink efficiency | 0.8 |
| Downlink time of a raw frame (s) | 7864.32 |
| Downlink time of a stored image (s) | 327.68 |
| Store (MB) | 20000 |
| Raw frames in the store | 198.682 |
| Stored images in the store | 4768.37 |
| Compression ratio (input) | 2.15 |
| Compressed frame (MB) | 46.8201 |
| Downlink time of a compressed frame (s) | 3657.82 |
| Compressed frames in the store | 427.167 |
| Daily downlink capacity (MB/day) | 258.048 |
| Raw data generated per day (MB/day) | 201.327 |
| Data stored per day (MB/day) | 93.6403 |
| Days to fill the store, no downlink | 213.583 |
| Days to fill the store, with downlink | inf |
| Downlink margin (%) | 175.574 |

## Findings

- The geometry gives a 273.5 km swath at 513 km, not the 240 km ruling. Restoring 240 km at 513 km needs a 26.332 deg FOV, a 96.3 mm focal length with the same detector, and gives a 29.3 m GSD.

## Checks

- **pass** Swath (flat Earth) meets the minimum: 273.5 km >= 240.0 km
- **FAIL** GSD at nadir within the maximum: 33.39 m <= 10.00 m
- **pass** Band 443: aggregated SNR meets the specification: 3109 >= 1000 at 1000 m (full resolution 103.8)
- **pass** Band 560: aggregated SNR meets the specification: 3943 >= 1000 at 1000 m (full resolution 131.7)
- **pass** Band 665: aggregated SNR meets the specification: 2636 >= 1000 at 1000 m (full resolution 88.0)
- **pass** Band 865: aggregated SNR meets the specification: 1183 >= 600 at 1000 m (full resolution 39.5)
- **pass** Band 443: system MTF at Nyquist along track meets the minimum: 0.280 >= 0.2
- **pass** Band 560: system MTF at Nyquist along track meets the minimum: 0.268 >= 0.2
- **pass** Band 665: system MTF at Nyquist along track meets the minimum: 0.257 >= 0.2
- **pass** Band 865: system MTF at Nyquist along track meets the minimum: 0.236 >= 0.2
- **pass** Daily downlink capacity carries the data stored per day: 93.6 MB/day generated vs 258.0 MB/day downlink

## Methods and validation status

| Method | Status |
|---|---|
| compressed volumes from an input compression ratio (`datavol.compressed`) | engineering estimate |
| raw data rate, frame size, downlink time and daily capacity (`datavol.raw`) | validated (closed form) |
| geolocation error from a pointing error (`geometry.geolocation`) | validated (closed form) |
| ground speed, matched line rate, along-track spacing and smear (`geometry.line_rate`) | validated (published case) |
| GSD, IFOV, FOV and flat-Earth swath (`geometry.nadir`) | validated (published case) |
| spherical-Earth swath, slant range, view zenith and off-nadir sample size (`geometry.spherical`) | validated (published case) |
| detector footprint MTF (`mtf.detector`) | validated (closed form) |
| diffraction MTF of a circular pupil (`mtf.diffraction`) | validated (published case) |
| Gaussian and sinusoidal jitter MTF (`mtf.jitter`) | validated (closed form) |
| linear smear MTF (`mtf.smear`) | validated (closed form) |
| system MTF (product of components, includes the aberration allocation) (`mtf.system`) | engineering estimate |
| focal-plane irradiance and signal electrons (etendue, exact cone, spectral integral) (`radiometry.camera_equation`) | validated (closed form) |
| photons from irradiance (EMVA 1288 Eq. 3/4) (`radiometry.photons`) | validated (published case) |
| EMVA 1288 linear noise model, SNR, threshold and SNR at full well (`radiometry.snr`) | validated (published case) |

Numbers from a method marked engineering estimate are written as estimated NUMBERS rows and may not close a verification item (TOOL_MAP principle 6).

## Result

```yaml
geometry:
  nadir:
    altitude_km: 513.0
    ifov_urad: 65.0887573964497
    gsd_m: 33.390532544378694
    fov_deg: 29.856081819680345
    swath_flat_km: 273.5352426035503
    swath_spherical_km: 274.34379562750667
    n_times_gsd_km: 273.5352426035503
    edge_slant_range_km: 532.4466544280895
    edge_view_zenith_deg: 16.16165742412802
    edge_cross_m: 36.082255629321295
    edge_along_m: 34.656291116621205
    edge_cross_flat_m: 35.76384655296035
    edge_along_flat_m: 34.55682106674149
    earth_radius_km: 6371.0
  vs_altitude:
  - altitude_km: 503.0
    gsd_m: 32.7396449704142
    swath_flat_km: 268.2031715976331
    swath_spherical_km: 268.9800199724215
    edge_cross_m: 35.37259469091784
    edge_along_m: 33.97881750337914
    edge_cross_flat_m: 35.06669554802935
    edge_along_flat_m: 33.88319882372509
    edge_slant_range_km: 522.0381961882796
    edge_view_zenith_deg: 16.137538627448425
  - altitude_km: 513.0
    gsd_m: 33.390532544378694
    swath_flat_km: 273.5352426035503
    swath_spherical_km: 274.34379562750667
    edge_cross_m: 36.082255629321295
    edge_along_m: 34.656291116621205
    edge_cross_flat_m: 35.76384655296035
    edge_along_flat_m: 34.55682106674149
    edge_slant_range_km: 532.4466544280895
    edge_view_zenith_deg: 16.16165742412802
  - altitude_km: 530.0
    gsd_m: 34.49704142011834
    swath_flat_km: 282.59976331360946
    swath_spherical_km: 283.4637167740611
    edge_cross_m: 37.289275714814494
    edge_along_m: 35.80817187509206
    edge_cross_flat_m: 36.94900326134305
    edge_along_flat_m: 35.70197887986937
    edge_slant_range_km: 550.1437315355053
    edge_view_zenith_deg: 16.202666134784877
  along_track:
    v_ground_km_s: 7.042311002405288
    line_rate_matched_hz: 210.907417934874
    dwell_matched_ms: 4.741416920237436
    integration_time_ms: 4.0983606557377055
    smear_px: 0.8643746636675164
    line_rate_hz: 244.0
    line_period_ms: 4.098360655737705
    oversampling: 1.1569057285379343
    along_spacing_m: 28.86193033772659
    strip_km: 59.109233331664065
    lines_per_frame: 2048
  geolocation:
  - angle_deg: 0.007
    ground_m: 62.674773750949555
    in_gsd: 1.8770222867110538
    in_ifov: 1.8770222773720835
    small_angle_m: 62.67477343911637
  swath_ruling:
    ruling_swath_km: 240.0
    geometry_swath_flat_km: 273.5352426035503
    difference_km: 33.53524260355026
    difference_pct: 13.973017751479277
    fov_for_ruling_flat_deg: 26.33158890888162
    fov_for_ruling_spherical_deg: 26.274220447931945
    focal_for_ruling_mm: 96.30720000000001
    gsd_at_that_focal_m: 29.296874999999996
    line_rate_matched_at_that_focal_hz: 240.37754888210054
    ruling_altitude_km: 450.0
    geometry_swath_at_ruling_altitude_km: 239.94319526627217
    gsd_at_ruling_altitude_m: 29.289940828402365
    line_rate_matched_at_ruling_altitude_hz: 243.77318091519197
radiometry:
  detector:
    gain_e_per_dn: 9.765625
    quant_noise_e: 2.8190931112774695
    threshold_e: 25.679693367894686
    snr_max: 198.43416524837116
    snr_max_db: 45.95232897142626
    dynamic_range_db: 63.84940315312945
    integration_time_ms: 4.0983606557377055
    f_number: 2.8
    aperture_mm: 30.178571428571434
    etendue_m2sr: 3.0303946993332672e-12
    n_aggregate:
      '300': 80.72272573237908
      '1000': 896.919174804212
  bands:
    '443':
      centre_nm: 443.00000000000006
      width_nm: 20.0
      transmittance: 0.65
      qe: 0.45
      responsivity_e_per_L: 162.02880585290552
      levels:
        typ:
          radiance: 70.2
          signal_e: 11374.422170873966
          signal_cone_e: 11022.92581207069
          cone_ratio: 0.9690976514215079
          signal_spectral_e: 11374.422170873979
          snr_full: 103.79838196924807
          shot_limit: 106.65093609937968
          noise:
            shot_e: 106.65093609937968
            dark_shot_e: 0.9053574604251853
            read_e: 25.0
            quant_e: 2.8190931112774695
          nedl: 0.676311120348657
          snr_aggregate:
            '300': 932.5851436896825
            '1000': 3108.617145632275
          nedl_aggregate:
            '300': 0.07527462824709015
            '1000': 0.022582388474127045
          well_fill: 0.28436055427184914
      saturation_radiance: 246.8696833840346
      snr_spec:
        value: 1000.0
        cell_m: 1000.0
        achieved: 3108.617145632275
        margin: 3.108617145632275
        side_for_spec_m: 321.6864455003853
    '560':
      centre_nm: 560.0
      width_nm: 35.0
      transmittance: 0.72
      qe: 0.6
      responsivity_e_per_L: 529.3860064122712
      levels:
        typ:
          radiance: 33.9
          signal_e: 17946.18561737599
          signal_cone_e: 17391.606333773518
          cone_ratio: 0.9690976514215079
          signal_spectral_e: 17946.18561737604
          snr_full: 131.6587885904991
          shot_limit: 133.96337416389596
          noise:
            shot_e: 133.96337416389596
            dark_shot_e: 0.9053574604251853
            read_e: 25.0
            quant_e: 2.8190931112774695
          nedl: 0.25748376058236283
          snr_aggregate:
            '300': 1182.8992701645059
            '1000': 3942.9975672150194
          nedl_aggregate:
            '300': 0.028658399624581325
            '1000': 0.008597519887374398
          well_fill: 0.4486546404343998
      saturation_radiance: 75.55923185632736
      snr_spec:
        value: 1000.0
        cell_m: 1000.0
        achieved: 3942.9975672150194
        margin: 3.9429975672150195
        side_for_spec_m: 253.61415596974626
    '665':
      centre_nm: 665.0000000000001
      width_nm: 30.000000000000004
      transmittance: 0.72
      qe: 0.58
      responsivity_e_per_L: 520.8780170235025
      levels:
        typ:
          radiance: 16.0
          signal_e: 8334.048272376043
          signal_cone_e: 8076.506607593096
          cone_ratio: 0.9690976514215078
          signal_spectral_e: 8334.048272376021
          snr_full: 88.00608180573253
          shot_limit: 91.2910087159521
          noise:
            shot_e: 91.2910087159521
            dark_shot_e: 0.9053574604251853
            read_e: 25.0
            quant_e: 2.8190931112774695
          nedl: 0.18180561697223285
          snr_aggregate:
            '300': 790.6979173401808
            '1000': 2635.6597244672694
          nedl_aggregate:
            '300': 0.020235287900873963
            '1000': 0.006070586370262188
          well_fill: 0.20835120680940108
      saturation_radiance: 76.79341168701148
      snr_spec:
        value: 1000.0
        cell_m: 1000.0
        achieved: 2635.6597244672694
        margin: 2.6356597244672693
        side_for_spec_m: 379.41164814138676
    '865':
      centre_nm: 865.0000000000001
      width_nm: 40.0
      transmittance: 0.7
      qe: 0.3
      responsivity_e_per_L: 454.2846185978319
      levels:
        typ:
          radiance: 4.5
          signal_e: 2044.2807836902437
          signal_cone_e: 1981.1077063203345
          cone_ratio: 0.9690976514215079
          signal_spectral_e: 2044.2807836902462
          snr_full: 39.50311915946969
          shot_limit: 45.21372339998381
          noise:
            shot_e: 45.21372339998381
            dark_shot_e: 0.9053574604251853
            read_e: 25.0
            quant_e: 2.8190931112774695
          nedl: 0.1139150552095393
          snr_aggregate:
            '300': 354.91903976344383
            '1000': 1183.0634658781462
          nedl_aggregate:
            '300': 0.01267894786089606
            '1000': 0.003803684358268818
          well_fill: 0.05110701959225609
      saturation_radiance: 88.05052683373177
      snr_spec:
        value: 600.0
        cell_m: 1000.0
        achieved: 1183.0634658781462
        margin: 1.9717724431302437
        side_for_spec_m: 507.15791443584243
  route: etendue
mtf:
  common:
    nyquist_cy_mm: 90.9090909090909
    detector_nyquist: 0.6366197723675814
    smear_px: 0.8643746636675164
    smear_nyquist: 0.719858598518277
    jitter_px: 0.1
    jitter_urad: 6.508875739644971
    jitter_nyquist: 0.9518498073692734
    sine_jitter_px: 0.0
    aberration_nyquist: 0.75
  bands:
    '443':
      cutoff_cy_mm: 806.1915511125444
      Q: 0.22552727272727274
      airy_diameter_um: 3.025757063112
      depth_of_focus_pm_um: 6.9462399999999995
      at:
        '0.5':
          diffraction: 0.8567297368529677
          aberration: 0.75
          detector: 0.6366197723675814
          jitter: 0.9518498073692734
          jitter_sine: 1.0
          smear: 0.719858598518277
          across: 0.389362080755062
          along: 0.2802856417684991
          diffraction_numeric: 0.8567521267690631
    '560':
      cutoff_cy_mm: 637.7551020408164
      Q: 0.2850909090909091
      airy_diameter_um: 3.82488477504
      depth_of_focus_pm_um: 8.7808
      at:
        '0.5':
          diffraction: 0.8191220148293259
          aberration: 0.75
          detector: 0.6366197723675814
          jitter: 0.9518498073692734
          jitter_sine: 1.0
          smear: 0.719858598518277
          across: 0.3722703185928526
          along: 0.26798198981220334
          diffraction_numeric: 0.8191735287819502
    '665':
      cutoff_cy_mm: 537.0569280343716
      Q: 0.3385454545454546
      airy_diameter_um: 4.542050670360001
      depth_of_focus_pm_um: 10.427200000000001
      at:
        '0.5':
          diffraction: 0.7855089869473123
          aberration: 0.75
          detector: 0.6366197723675814
          jitter: 0.9518498073692734
          jitter_sine: 1.0
          smear: 0.719858598518277
          across: 0.3569940442747769
          along: 0.2569852323910126
          diffraction_numeric: 0.785532130273122
    '865':
      cutoff_cy_mm: 412.88191577208914
      Q: 0.4403636363636364
      airy_diameter_um: 5.90808094716
      depth_of_focus_pm_um: 13.563199999999998
      at:
        '0.5':
          diffraction: 0.721937749265096
          aberration: 0.75
          detector: 0.6366197723675814
          jitter: 0.9518498073692734
          jitter_sine: 1.0
          smear: 0.719858598518277
          across: 0.32810251837648735
          along: 0.23618741904881543
          diffraction_numeric: 0.7219577955576321
datavol:
  bytes_per_line: 49152.0
  n_bands: 4
  raw_rate_mbps: 95.944704
  raw_rate_matched_mbps: 82.9321712506794
  frame_MB: 100.663296
  lines_per_frame: 2048
  frame_readout_s: 8.39344262295082
  image_MB: 4.194304
  image_lines: 85.33333333333333
  image_strip_km: 2.4628847221526695
  image_readout_s: 0.34972677595628415
  frame_to_image: 24.0
  downlink_rate_bps: 128000.0
  downlink_efficiency: 0.8
  frame_downlink_s: 7864.32
  image_downlink_s: 327.68
  storage_MB: 20000.0
  raw_frames_in_store: 198.6821492513021
  images_in_store: 4768.37158203125
  compression_ratio: 2.15
  frame_compressed_MB: 46.8201376744186
  frame_compressed_downlink_s: 3657.8232558139534
  compressed_frames_in_store: 427.16662089029944
  capacity_MB_per_day: 258.048
  generated_raw_MB_per_day: 201.326592
  generated_stored_MB_per_day: 93.6402753488372
  days_to_fill_no_downlink: 213.58331044514972
  days_to_fill_with_downlink: .inf
  downlink_margin_pct: 175.57373046875
```

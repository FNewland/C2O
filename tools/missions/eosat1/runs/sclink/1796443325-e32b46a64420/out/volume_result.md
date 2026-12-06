# EOSAT-1 contacts and downlink volume over 48 h from the TLE epoch (books/S8 Ch. 2 WE 2.2)

| Station | Complete passes | Mean pass (s) | Highest elevation (deg) | Volume (MB/day) |
|---|---|---|---|---|
| Iqaluit | 18 | 391 | 78.3 | 38.83 |
| Troll | 22 | 463 | 81.5 | 58.65 |
| Svalbard | 26 | 459 | 85.5 | 68.87 |
| Inuvik | 21 | 438 | 66.2 | 48.84 |
| O'Higgins | 16 | 440 | 85.1 | 36.29 |

## Methods used

- `contacts`: benchmarked (see VALIDATION.md)
- `data_volume`: benchmarked (see VALIDATION.md)
- `budget`: benchmarked (see VALIDATION.md)

## Result

```yaml
start_utc: '2026-08-20T12:00:00+00:00'
duration_s: 172800.0
step_s: 2.0
margin_policy_db: 3.0
fixed_tier: null
passes_complete: 103
passes_per_day: 51.5
mean_pass_s: 440.873786407767
contact_s_per_day_union: 19781.0
volume_bits_per_day_best_station: 1919776000.0
mean_volume_bits_per_pass: 39063611.65048543
per_station:
  Iqaluit:
    passes: 18
    contact_s: 7080.0
    mean_pass_s: 391.3333333333333
    max_elevation_deg: 78.26471995277006
    volume_bits: 621312000.0
  Troll:
    passes: 22
    contact_s: 10222.0
    mean_pass_s: 462.6363636363636
    max_elevation_deg: 81.47156644469737
    volume_bits: 938368000.0
  Svalbard:
    passes: 26
    contact_s: 11998.0
    mean_pass_s: 459.46153846153845
    max_elevation_deg: 85.54584264426651
    volume_bits: 1101856000.0
  Inuvik:
    passes: 21
    contact_s: 9246.0
    mean_pass_s: 438.2857142857143
    max_elevation_deg: 66.15077728938697
    volume_bits: 781408000.0
  O'Higgins:
    passes: 16
    contact_s: 7070.0
    mean_pass_s: 439.875
    max_elevation_deg: 85.05552222291513
    volume_bits: 580608000.0
passes:
- station: Iqaluit
  start_s: 840.0
  duration_s: 486.0
  max_elevation_deg: 24.739642099742426
  volume_mbit: 48.576
  rung_time_s:
    SAFE: 0.0
    LOW: 124.0
    HIGH: 364.0
- station: Iqaluit
  start_s: 6412.0
  duration_s: 548.0
  max_elevation_deg: 71.14088061076578
  volume_mbit: 58.08
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 440.0
- station: Iqaluit
  start_s: 12138.0
  duration_s: 414.0
  max_elevation_deg: 14.27807158695129
  volume_mbit: 34.208
  rung_time_s:
    SAFE: 0.0
    LOW: 170.0
    HIGH: 246.0
- station: Iqaluit
  start_s: 47116.0
  duration_s: 180.0
  max_elevation_deg: 6.2287824254037085
  volume_mbit: 2.912
  rung_time_s:
    SAFE: 0.0
    LOW: 182.0
    HIGH: 0.0
- station: Iqaluit
  start_s: 52636.0
  duration_s: 516.0
  max_elevation_deg: 31.5231370846447
  volume_mbit: 52.864
  rung_time_s:
    SAFE: 0.0
    LOW: 120.0
    HIGH: 398.0
- station: Iqaluit
  start_s: 58256.0
  duration_s: 534.0
  max_elevation_deg: 47.56548141138587
  volume_mbit: 56.064
  rung_time_s:
    SAFE: 0.0
    LOW: 112.0
    HIGH: 424.0
- station: Iqaluit
  start_s: 63898.0
  duration_s: 398.0
  max_elevation_deg: 13.842924013766465
  volume_mbit: 32.16
  rung_time_s:
    SAFE: 0.0
    LOW: 170.0
    HIGH: 230.0
- station: Iqaluit
  start_s: 69588.0
  duration_s: 86.0
  max_elevation_deg: 5.297218637511187
  volume_mbit: 1.408
  rung_time_s:
    SAFE: 0.0
    LOW: 88.0
    HIGH: 0.0
- station: Iqaluit
  start_s: 80548.0
  duration_s: 216.0
  max_elevation_deg: 6.927756357717158
  volume_mbit: 3.488
  rung_time_s:
    SAFE: 0.0
    LOW: 218.0
    HIGH: 0.0
- station: Iqaluit
  start_s: 85974.0
  duration_s: 454.0
  max_elevation_deg: 18.981298158860934
  volume_mbit: 42.688
  rung_time_s:
    SAFE: 0.0
    LOW: 140.0
    HIGH: 316.0
- station: Iqaluit
  start_s: 91518.0
  duration_s: 546.0
  max_elevation_deg: 78.26471995277006
  volume_mbit: 58.048
  rung_time_s:
    SAFE: 0.0
    LOW: 108.0
    HIGH: 440.0
- station: Iqaluit
  start_s: 97202.0
  duration_s: 470.0
  max_elevation_deg: 20.106626749892268
  volume_mbit: 44.96
  rung_time_s:
    SAFE: 0.0
    LOW: 138.0
    HIGH: 334.0
- station: Iqaluit
  start_s: 137748.0
  duration_s: 482.0
  max_elevation_deg: 22.203602957723028
  volume_mbit: 47.168
  rung_time_s:
    SAFE: 0.0
    LOW: 132.0
    HIGH: 352.0
- station: Iqaluit
  start_s: 143358.0
  duration_s: 546.0
  max_elevation_deg: 69.92628762453823
  volume_mbit: 57.824
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 438.0
- station: Iqaluit
  start_s: 148998.0
  duration_s: 440.0
  max_elevation_deg: 17.642512519596956
  volume_mbit: 40.672
  rung_time_s:
    SAFE: 0.0
    LOW: 142.0
    HIGH: 300.0
- station: Iqaluit
  start_s: 154664.0
  duration_s: 192.0
  max_elevation_deg: 6.508373658154134
  volume_mbit: 3.104
  rung_time_s:
    SAFE: 0.0
    LOW: 194.0
    HIGH: 0.0
- station: Iqaluit
  start_s: 165722.0
  duration_s: 126.0
  max_elevation_deg: 5.613889788793406
  volume_mbit: 2.048
  rung_time_s:
    SAFE: 0.0
    LOW: 128.0
    HIGH: 0.0
- station: Iqaluit
  start_s: 171116.0
  duration_s: 410.0
  max_elevation_deg: 14.836420085115222
  volume_mbit: 35.04
  rung_time_s:
    SAFE: 0.0
    LOW: 158.0
    HIGH: 254.0
- station: Troll
  start_s: 4176.0
  duration_s: 520.0
  max_elevation_deg: 31.50251555938332
  volume_mbit: 53.376
  rung_time_s:
    SAFE: 0.0
    LOW: 120.0
    HIGH: 402.0
- station: Troll
  start_s: 9776.0
  duration_s: 466.0
  max_elevation_deg: 19.47278026093957
  volume_mbit: 44.224
  rung_time_s:
    SAFE: 0.0
    LOW: 140.0
    HIGH: 328.0
- station: Troll
  start_s: 15344.0
  duration_s: 452.0
  max_elevation_deg: 17.761436033716368
  volume_mbit: 41.76
  rung_time_s:
    SAFE: 0.0
    LOW: 146.0
    HIGH: 308.0
- station: Troll
  start_s: 20888.0
  duration_s: 494.0
  max_elevation_deg: 24.052320038694113
  volume_mbit: 49.152
  rung_time_s:
    SAFE: 0.0
    LOW: 128.0
    HIGH: 368.0
- station: Troll
  start_s: 26448.0
  duration_s: 548.0
  max_elevation_deg: 48.871690424693284
  volume_mbit: 57.632
  rung_time_s:
    SAFE: 0.0
    LOW: 114.0
    HIGH: 436.0
- station: Troll
  start_s: 32064.0
  duration_s: 556.0
  max_elevation_deg: 56.876305525519264
  volume_mbit: 58.88
  rung_time_s:
    SAFE: 0.0
    LOW: 112.0
    HIGH: 446.0
- station: Troll
  start_s: 37768.0
  duration_s: 472.0
  max_elevation_deg: 19.07124322275446
  volume_mbit: 44.544
  rung_time_s:
    SAFE: 0.0
    LOW: 144.0
    HIGH: 330.0
- station: Troll
  start_s: 43620.0
  duration_s: 188.0
  max_elevation_deg: 6.269970242048764
  volume_mbit: 3.04
  rung_time_s:
    SAFE: 0.0
    LOW: 190.0
    HIGH: 0.0
- station: Troll
  start_s: 72438.0
  duration_s: 320.0
  max_elevation_deg: 9.219909089759295
  volume_mbit: 5.152
  rung_time_s:
    SAFE: 0.0
    LOW: 322.0
    HIGH: 0.0
- station: Troll
  start_s: 78038.0
  duration_s: 510.0
  max_elevation_deg: 26.131469218949114
  volume_mbit: 51.424
  rung_time_s:
    SAFE: 0.0
    LOW: 126.0
    HIGH: 386.0
- station: Troll
  start_s: 83660.0
  duration_s: 560.0
  max_elevation_deg: 81.47156644469737
  volume_mbit: 59.616
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 452.0
- station: Troll
  start_s: 89284.0
  duration_s: 532.0
  max_elevation_deg: 37.324715336113314
  volume_mbit: 55.36
  rung_time_s:
    SAFE: 0.0
    LOW: 116.0
    HIGH: 418.0
- station: Troll
  start_s: 94890.0
  duration_s: 476.0
  max_elevation_deg: 21.024448932512886
  volume_mbit: 46.176
  rung_time_s:
    SAFE: 0.0
    LOW: 134.0
    HIGH: 344.0
- station: Troll
  start_s: 100466.0
  duration_s: 448.0
  max_elevation_deg: 17.507790956309744
  volume_mbit: 41.472
  rung_time_s:
    SAFE: 0.0
    LOW: 144.0
    HIGH: 306.0
- station: Troll
  start_s: 106012.0
  duration_s: 480.0
  max_elevation_deg: 21.685737788100827
  volume_mbit: 46.912
  rung_time_s:
    SAFE: 0.0
    LOW: 132.0
    HIGH: 350.0
- station: Troll
  start_s: 111564.0
  duration_s: 538.0
  max_elevation_deg: 39.80003137683277
  volume_mbit: 56.128
  rung_time_s:
    SAFE: 0.0
    LOW: 116.0
    HIGH: 424.0
- station: Troll
  start_s: 117166.0
  duration_s: 558.0
  max_elevation_deg: 74.65545258048142
  volume_mbit: 59.584
  rung_time_s:
    SAFE: 0.0
    LOW: 108.0
    HIGH: 452.0
- station: Troll
  start_s: 122846.0
  duration_s: 502.0
  max_elevation_deg: 24.087604293782803
  volume_mbit: 49.952
  rung_time_s:
    SAFE: 0.0
    LOW: 130.0
    HIGH: 374.0
- station: Troll
  start_s: 128648.0
  duration_s: 292.0
  max_elevation_deg: 8.404804684452087
  volume_mbit: 4.704
  rung_time_s:
    SAFE: 0.0
    LOW: 294.0
    HIGH: 0.0
- station: Troll
  start_s: 157566.0
  duration_s: 228.0
  max_elevation_deg: 6.963631822429392
  volume_mbit: 3.68
  rung_time_s:
    SAFE: 0.0
    LOW: 230.0
    HIGH: 0.0
- station: Troll
  start_s: 163144.0
  duration_s: 482.0
  max_elevation_deg: 20.651729386457642
  volume_mbit: 46.496
  rung_time_s:
    SAFE: 0.0
    LOW: 138.0
    HIGH: 346.0
- station: Troll
  start_s: 168766.0
  duration_s: 556.0
  max_elevation_deg: 62.535692238994976
  volume_mbit: 59.104
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 448.0
- station: Svalbard
  start_s: 1182.0
  duration_s: 218.0
  max_elevation_deg: 6.826229898121831
  volume_mbit: 3.52
  rung_time_s:
    SAFE: 0.0
    LOW: 220.0
    HIGH: 0.0
- station: Svalbard
  start_s: 18490.0
  duration_s: 100.0
  max_elevation_deg: 5.352969029687371
  volume_mbit: 1.632
  rung_time_s:
    SAFE: 0.0
    LOW: 102.0
    HIGH: 0.0
- station: Svalbard
  start_s: 24098.0
  duration_s: 344.0
  max_elevation_deg: 10.365360423851373
  volume_mbit: 14.496
  rung_time_s:
    SAFE: 0.0
    LOW: 266.0
    HIGH: 80.0
- station: Svalbard
  start_s: 29734.0
  duration_s: 470.0
  max_elevation_deg: 20.08217097386155
  volume_mbit: 44.96
  rung_time_s:
    SAFE: 0.0
    LOW: 138.0
    HIGH: 334.0
- station: Svalbard
  start_s: 35372.0
  duration_s: 532.0
  max_elevation_deg: 40.93575890568007
  volume_mbit: 55.584
  rung_time_s:
    SAFE: 0.0
    LOW: 114.0
    HIGH: 420.0
- station: Svalbard
  start_s: 41004.0
  duration_s: 548.0
  max_elevation_deg: 85.54584264426651
  volume_mbit: 58.304
  rung_time_s:
    SAFE: 0.0
    LOW: 108.0
    HIGH: 442.0
- station: Svalbard
  start_s: 46624.0
  duration_s: 542.0
  max_elevation_deg: 55.605598747966305
  volume_mbit: 57.088
  rung_time_s:
    SAFE: 0.0
    LOW: 112.0
    HIGH: 432.0
- station: Svalbard
  start_s: 52232.0
  duration_s: 530.0
  max_elevation_deg: 42.98915368254994
  volume_mbit: 55.552
  rung_time_s:
    SAFE: 0.0
    LOW: 112.0
    HIGH: 420.0
- station: Svalbard
  start_s: 57830.0
  duration_s: 532.0
  max_elevation_deg: 45.80560891945996
  volume_mbit: 55.808
  rung_time_s:
    SAFE: 0.0
    LOW: 112.0
    HIGH: 422.0
- station: Svalbard
  start_s: 63430.0
  duration_s: 546.0
  max_elevation_deg: 67.26014943798505
  volume_mbit: 57.824
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 438.0
- station: Svalbard
  start_s: 69054.0
  duration_s: 548.0
  max_elevation_deg: 65.10897574075331
  volume_mbit: 58.08
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 440.0
- station: Svalbard
  start_s: 74722.0
  duration_s: 514.0
  max_elevation_deg: 30.486326068047777
  volume_mbit: 52.608
  rung_time_s:
    SAFE: 0.0
    LOW: 120.0
    HIGH: 396.0
- station: Svalbard
  start_s: 80444.0
  duration_s: 430.0
  max_elevation_deg: 15.420270662925414
  volume_mbit: 37.376
  rung_time_s:
    SAFE: 0.0
    LOW: 160.0
    HIGH: 272.0
- station: Svalbard
  start_s: 86236.0
  duration_s: 272.0
  max_elevation_deg: 7.957042989554907
  volume_mbit: 4.384
  rung_time_s:
    SAFE: 0.0
    LOW: 274.0
    HIGH: 0.0
- station: Svalbard
  start_s: 109200.0
  duration_s: 304.0
  max_elevation_deg: 8.895973923933473
  volume_mbit: 4.896
  rung_time_s:
    SAFE: 0.0
    LOW: 306.0
    HIGH: 0.0
- station: Svalbard
  start_s: 114836.0
  duration_s: 448.0
  max_elevation_deg: 17.22453913231449
  volume_mbit: 41.024
  rung_time_s:
    SAFE: 0.0
    LOW: 148.0
    HIGH: 302.0
- station: Svalbard
  start_s: 120474.0
  duration_s: 524.0
  max_elevation_deg: 34.44237470030441
  volume_mbit: 53.888
  rung_time_s:
    SAFE: 0.0
    LOW: 120.0
    HIGH: 406.0
- station: Svalbard
  start_s: 126108.0
  duration_s: 548.0
  max_elevation_deg: 73.5463652135001
  volume_mbit: 58.304
  rung_time_s:
    SAFE: 0.0
    LOW: 108.0
    HIGH: 442.0
- station: Svalbard
  start_s: 131732.0
  duration_s: 544.0
  max_elevation_deg: 61.75060449840349
  volume_mbit: 57.568
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 436.0
- station: Svalbard
  start_s: 137342.0
  duration_s: 532.0
  max_elevation_deg: 44.32430948328837
  volume_mbit: 55.808
  rung_time_s:
    SAFE: 0.0
    LOW: 112.0
    HIGH: 422.0
- station: Svalbard
  start_s: 142940.0
  duration_s: 532.0
  max_elevation_deg: 43.88108050693372
  volume_mbit: 55.584
  rung_time_s:
    SAFE: 0.0
    LOW: 114.0
    HIGH: 420.0
- station: Svalbard
  start_s: 148540.0
  duration_s: 542.0
  max_elevation_deg: 59.91467317456793
  volume_mbit: 57.312
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 434.0
- station: Svalbard
  start_s: 154156.0
  duration_s: 550.0
  max_elevation_deg: 76.82191981572329
  volume_mbit: 58.336
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 442.0
- station: Svalbard
  start_s: 159812.0
  duration_s: 526.0
  max_elevation_deg: 36.08554361707179
  volume_mbit: 54.592
  rung_time_s:
    SAFE: 0.0
    LOW: 116.0
    HIGH: 412.0
- station: Svalbard
  start_s: 165522.0
  duration_s: 454.0
  max_elevation_deg: 17.95764470375859
  volume_mbit: 42.24
  rung_time_s:
    SAFE: 0.0
    LOW: 144.0
    HIGH: 312.0
- station: Svalbard
  start_s: 171296.0
  duration_s: 316.0
  max_elevation_deg: 9.27557289559125
  volume_mbit: 5.088
  rung_time_s:
    SAFE: 0.0
    LOW: 318.0
    HIGH: 0.0
- station: Inuvik
  start_s: 1306.0
  duration_s: 326.0
  max_elevation_deg: 10.08391213246035
  volume_mbit: 9.28
  rung_time_s:
    SAFE: 0.0
    LOW: 292.0
    HIGH: 36.0
- station: Inuvik
  start_s: 6834.0
  duration_s: 344.0
  max_elevation_deg: 10.832564732397628
  volume_mbit: 18.528
  rung_time_s:
    SAFE: 0.0
    LOW: 230.0
    HIGH: 116.0
- station: Inuvik
  start_s: 12332.0
  duration_s: 452.0
  max_elevation_deg: 18.839701862231095
  volume_mbit: 42.432
  rung_time_s:
    SAFE: 0.0
    LOW: 140.0
    HIGH: 314.0
- station: Inuvik
  start_s: 17872.0
  duration_s: 536.0
  max_elevation_deg: 50.20400673086491
  volume_mbit: 56.544
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 428.0
- station: Inuvik
  start_s: 23502.0
  duration_s: 530.0
  max_elevation_deg: 40.15972246074277
  volume_mbit: 55.328
  rung_time_s:
    SAFE: 0.0
    LOW: 114.0
    HIGH: 418.0
- station: Inuvik
  start_s: 29262.0
  duration_s: 362.0
  max_elevation_deg: 11.178458361381171
  volume_mbit: 21.504
  rung_time_s:
    SAFE: 0.0
    LOW: 224.0
    HIGH: 140.0
- station: Inuvik
  start_s: 63976.0
  duration_s: 370.0
  max_elevation_deg: 11.558273968123835
  volume_mbit: 23.872
  rung_time_s:
    SAFE: 0.0
    LOW: 212.0
    HIGH: 160.0
- station: Inuvik
  start_s: 69570.0
  duration_s: 532.0
  max_elevation_deg: 41.59864389475345
  volume_mbit: 55.808
  rung_time_s:
    SAFE: 0.0
    LOW: 112.0
    HIGH: 422.0
- station: Inuvik
  start_s: 75194.0
  duration_s: 534.0
  max_elevation_deg: 48.61866047982023
  volume_mbit: 56.288
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 426.0
- station: Inuvik
  start_s: 80818.0
  duration_s: 450.0
  max_elevation_deg: 18.496819827456957
  volume_mbit: 42.176
  rung_time_s:
    SAFE: 0.0
    LOW: 140.0
    HIGH: 312.0
- station: Inuvik
  start_s: 86422.0
  duration_s: 342.0
  max_elevation_deg: 10.741148696360302
  volume_mbit: 17.824
  rung_time_s:
    SAFE: 0.0
    LOW: 234.0
    HIGH: 110.0
- station: Inuvik
  start_s: 91966.0
  duration_s: 330.0
  max_elevation_deg: 10.139425104137521
  volume_mbit: 10.688
  rung_time_s:
    SAFE: 0.0
    LOW: 284.0
    HIGH: 48.0
- station: Inuvik
  start_s: 97464.0
  duration_s: 426.0
  max_elevation_deg: 16.04331195774525
  volume_mbit: 37.76
  rung_time_s:
    SAFE: 0.0
    LOW: 152.0
    HIGH: 276.0
- station: Inuvik
  start_s: 102990.0
  duration_s: 524.0
  max_elevation_deg: 37.99475384774294
  volume_mbit: 54.336
  rung_time_s:
    SAFE: 0.0
    LOW: 116.0
    HIGH: 410.0
- station: Inuvik
  start_s: 108596.0
  duration_s: 542.0
  max_elevation_deg: 56.10404004611234
  volume_mbit: 57.536
  rung_time_s:
    SAFE: 0.0
    LOW: 108.0
    HIGH: 436.0
- station: Inuvik
  start_s: 114320.0
  duration_s: 424.0
  max_elevation_deg: 15.037604759999239
  volume_mbit: 36.384
  rung_time_s:
    SAFE: 0.0
    LOW: 162.0
    HIGH: 264.0
- station: Inuvik
  start_s: 149102.0
  duration_s: 286.0
  max_elevation_deg: 8.364345503603722
  volume_mbit: 4.608
  rung_time_s:
    SAFE: 0.0
    LOW: 288.0
    HIGH: 0.0
- station: Inuvik
  start_s: 154678.0
  duration_s: 512.0
  max_elevation_deg: 30.431138320644504
  volume_mbit: 52.352
  rung_time_s:
    SAFE: 0.0
    LOW: 120.0
    HIGH: 394.0
- station: Inuvik
  start_s: 160298.0
  duration_s: 544.0
  max_elevation_deg: 66.15077728938697
  volume_mbit: 57.792
  rung_time_s:
    SAFE: 0.0
    LOW: 108.0
    HIGH: 438.0
- station: Inuvik
  start_s: 165924.0
  duration_s: 474.0
  max_elevation_deg: 22.103881544929934
  volume_mbit: 46.144
  rung_time_s:
    SAFE: 0.0
    LOW: 132.0
    HIGH: 344.0
- station: Inuvik
  start_s: 171536.0
  duration_s: 364.0
  max_elevation_deg: 11.744692111059502
  volume_mbit: 24.224
  rung_time_s:
    SAFE: 0.0
    LOW: 202.0
    HIGH: 164.0
- station: O'Higgins
  start_s: 4458.0
  duration_s: 450.0
  max_elevation_deg: 16.88105421172267
  volume_mbit: 41.056
  rung_time_s:
    SAFE: 0.0
    LOW: 150.0
    HIGH: 302.0
- station: O'Higgins
  start_s: 10056.0
  duration_s: 560.0
  max_elevation_deg: 85.05552222291513
  volume_mbit: 59.616
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 452.0
- station: O'Higgins
  start_s: 15692.0
  duration_s: 482.0
  max_elevation_deg: 22.02830116601571
  volume_mbit: 47.168
  rung_time_s:
    SAFE: 0.0
    LOW: 132.0
    HIGH: 352.0
- station: O'Higgins
  start_s: 21350.0
  duration_s: 260.0
  max_elevation_deg: 7.8081493264111685
  volume_mbit: 4.192
  rung_time_s:
    SAFE: 0.0
    LOW: 262.0
    HIGH: 0.0
- station: O'Higgins
  start_s: 37840.0
  duration_s: 374.0
  max_elevation_deg: 11.926214695439834
  volume_mbit: 25.504
  rung_time_s:
    SAFE: 0.0
    LOW: 202.0
    HIGH: 174.0
- station: O'Higgins
  start_s: 43328.0
  duration_s: 532.0
  max_elevation_deg: 38.011762143271625
  volume_mbit: 55.36
  rung_time_s:
    SAFE: 0.0
    LOW: 116.0
    HIGH: 418.0
- station: O'Higgins
  start_s: 48944.0
  duration_s: 540.0
  max_elevation_deg: 40.69408238675017
  volume_mbit: 56.608
  rung_time_s:
    SAFE: 0.0
    LOW: 114.0
    HIGH: 428.0
- station: O'Higgins
  start_s: 54746.0
  duration_s: 294.0
  max_elevation_deg: 8.501457435154999
  volume_mbit: 4.736
  rung_time_s:
    SAFE: 0.0
    LOW: 296.0
    HIGH: 0.0
- station: O'Higgins
  start_s: 89582.0
  duration_s: 382.0
  max_elevation_deg: 11.867029205443973
  volume_mbit: 25.856
  rung_time_s:
    SAFE: 0.0
    LOW: 208.0
    HIGH: 176.0
- station: O'Higgins
  start_s: 95162.0
  duration_s: 554.0
  max_elevation_deg: 57.177345017477215
  volume_mbit: 58.624
  rung_time_s:
    SAFE: 0.0
    LOW: 112.0
    HIGH: 444.0
- station: O'Higgins
  start_s: 100792.0
  duration_s: 512.0
  max_elevation_deg: 29.13178537096511
  volume_mbit: 52.128
  rung_time_s:
    SAFE: 0.0
    LOW: 122.0
    HIGH: 392.0
- station: O'Higgins
  start_s: 106444.0
  duration_s: 326.0
  max_elevation_deg: 9.797049812662406
  volume_mbit: 5.248
  rung_time_s:
    SAFE: 0.0
    LOW: 328.0
    HIGH: 0.0
- station: O'Higgins
  start_s: 122994.0
  duration_s: 316.0
  max_elevation_deg: 9.46669345628399
  volume_mbit: 5.088
  rung_time_s:
    SAFE: 0.0
    LOW: 318.0
    HIGH: 0.0
- station: O'Higgins
  start_s: 128454.0
  duration_s: 508.0
  max_elevation_deg: 27.87859584600735
  volume_mbit: 51.616
  rung_time_s:
    SAFE: 0.0
    LOW: 122.0
    HIGH: 388.0
- station: O'Higgins
  start_s: 134038.0
  duration_s: 554.0
  max_elevation_deg: 60.81542949102608
  volume_mbit: 58.848
  rung_time_s:
    SAFE: 0.0
    LOW: 110.0
    HIGH: 446.0
- station: O'Higgins
  start_s: 139782.0
  duration_s: 394.0
  max_elevation_deg: 12.53858032375605
  volume_mbit: 28.96
  rung_time_s:
    SAFE: 0.0
    LOW: 194.0
    HIGH: 202.0
```

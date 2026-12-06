# EOSAT-1 atomic-oxygen flux, fluence and erosion over the 2-year active phase (books/D3 Ch. 10)

## Atomic-oxygen flux and fluence per face

| F10.7 (sfu) | Face | Flux (cm⁻² s⁻¹) | Flux / ram | Fluence (cm⁻²) |
|---|---|---|---|---|
| 70 | +X (ram) | 1.855e+12 | 1 | 1.756e+20 |
| 70 | -X (wake) | 4.117e-18 | 2.22e-30 | 3.898e-10 |
| 70 | +Y | 8.155e+10 | 0.04397 | 7.721e+18 |
| 70 | -Y (sun side) | 5.927e+10 | 0.03196 | 5.611e+18 |
| 70 | +Z (zenith) | 6.129e+10 | 0.03305 | 5.803e+18 |
| 70 | -Z (nadir) | 6.175e+10 | 0.03329 | 5.846e+18 |
| 70 | wing front | 4.752e+11 | 0.2562 | 4.499e+19 |
| 70 | wing back | 7.134e+11 | 0.3846 | 6.754e+19 |
| 70 | tumbling | 4.674e+11 | 0.252 | 4.425e+19 |
| 70 | cold beam ram | 1.857e+12 | 1.001 | 1.758e+20 |
| 140 | +X (ram) | 1.227e+13 | 1 | 1.162e+21 |
| 140 | -X (wake) | 6.736e-11 | 5.49e-24 | 0.006377 |
| 140 | +Y | 5.875e+11 | 0.04788 | 5.562e+19 |
| 140 | -Y (sun side) | 4.584e+11 | 0.03736 | 4.34e+19 |
| 140 | +Z (zenith) | 4.652e+11 | 0.03791 | 4.404e+19 |
| 140 | -Z (nadir) | 4.678e+11 | 0.03812 | 4.428e+19 |
| 140 | wing front | 3.348e+12 | 0.2729 | 3.17e+20 |
| 140 | wing back | 4.116e+12 | 0.3354 | 3.897e+20 |
| 140 | tumbling | 3.099e+12 | 0.2525 | 2.934e+20 |
| 140 | cold beam ram | 1.228e+13 | 1.001 | 1.163e+21 |
| 200 | +X (ram) | 2.862e+13 | 1 | 2.709e+21 |
| 200 | -X (wake) | 1.101e-07 | 3.847e-21 | 10.42 |
| 200 | +Y | 1.433e+12 | 0.05008 | 1.357e+20 |
| 200 | -Y (sun side) | 1.157e+12 | 0.04043 | 1.095e+20 |
| 200 | +Z (zenith) | 1.166e+12 | 0.04075 | 1.104e+20 |
| 200 | -Z (nadir) | 1.171e+12 | 0.04094 | 1.109e+20 |
| 200 | wing front | 8.004e+12 | 0.2797 | 7.577e+20 |
| 200 | wing back | 9.12e+12 | 0.3187 | 8.635e+20 |
| 200 | tumbling | 7.237e+12 | 0.2529 | 6.852e+20 |
| 200 | cold beam ram | 2.865e+13 | 1.001 | 2.712e+21 |

## Ram fluence along the F10.7 forecast

| Scenario | Mean F10.7 (sfu) | Source | Fluence (cm⁻²) | Erosion (µm) |
|---|---|---|---|---|
| predicted_f10.7 | 109.0 | table | 8.099e+20 | Kapton H 24.3, polyethylene 32.2, Mylar D 24.3, FEP Teflon 0.3 |
| high75_f10.7 | 124.4 | table | 1.145e+21 | Kapton H 34.4, polyethylene 45.5, Mylar D 34.4, FEP Teflon 0.424 |
| low75_f10.7 | 93.4 | table | 5.314e+20 | Kapton H 15.9, polyethylene 21.1, Mylar D 15.9, FEP Teflon 0.197 |

## Erosion depth on the ram face

| F10.7 (sfu) | Material | Erosion yield (10⁻²⁴ cm³/atom) | Face | Recession (µm) |
|---|---|---|---|---|
| 70 | Kapton H | 3 | +X (ram) | 5.268 |
| 70 | polyethylene | 3.97 | +X (ram) | 6.971 |
| 70 | Mylar D | 3 | +X (ram) | 5.268 |
| 70 | FEP Teflon | 0.037 | +X (ram) | 0.06497 |
| 140 | Kapton H | 3 | +X (ram) | 34.85 |
| 140 | polyethylene | 3.97 | +X (ram) | 46.12 |
| 140 | Mylar D | 3 | +X (ram) | 34.85 |
| 140 | FEP Teflon | 0.037 | +X (ram) | 0.4298 |
| 200 | Kapton H | 3 | +X (ram) | 81.28 |
| 200 | polyethylene | 3.97 | +X (ram) | 107.6 |
| 200 | Mylar D | 3 | +X (ram) | 81.28 |
| 200 | FEP Teflon | 0.037 | +X (ram) | 1.002 |

> **Engineering estimate**: forecast fluence from the global-mean table: F10.7 changes month by month but season and local time do not

## Checks

- **FAIL** Kapton H recession on +X (ram) at F10.7 140 within the limit: 34.9 um vs 25 um

## Result

```yaml
track:
  points: 2880
  step_s: 30.0
  mean_h_km: 505.76147086101787
  v_rel_mean_m_s: 7685.274227158277
duration_yr: 3.0
density_source: file
yield_set:
  source: Banks, B. A., de Groh, K. K., Miller, S. K., Low Earth Orbital Atomic Oxygen
    Interactions with Spacecraft Materials, NASA/TM-2004-213400, 2004, Table 1 (as
    read by books/D3 SOURCES.md BANKS2004)
  url: https://ntrs.nasa.gov/citations/20040191331
  checked: '2026-12-01'
  status: V
constant:
  F70:
    atmosphere:
      rho: 7.623406515277777e-14
      n_O: 2415555410694.4443
      T: 764.9914764930555
    source: NRLMSIS output file eosat1_msis_track.csv
    speed_ratio: 8.61877214303322
    flux_cm2_s:
      +X (ram): 1854783967325.6116
      -X (wake): 4.117376044109168e-18
      +Y: 81552482446.92871
      -Y (sun side): 59270038149.204956
      +Z (zenith): 61293438578.49187
      -Z (nadir): 61750305713.47774
      wing front: 475202869160.5412
      wing back: 713418562422.3633
      tumbling: 467374036669.981
      cold beam ram: 1856664082544.147
    ratio_to_ram:
      +X (ram): 1.0
      -X (wake): 2.2198682523905777e-30
      +Y: 0.043968722979915636
      -Y (sun side): 0.03195522454006632
      +Z (zenith): 0.0330461334895352
      -Z (nadir): 0.033292451736314434
      wing front: 0.2562038908745421
      wing back: 0.384637011635933
      tumbling: 0.2519830044379138
      cold beam ram: 1.0010136572515482
    fluence_cm2:
      +X (ram): 1.7559759158182416e+20
      -X (wake): 3.898035187487384e-10
      +Y: 7.720801860201594e+18
      -Y (sun side): 5.611260467692051e+18
      +Z (zenith): 5.802821451853844e+18
      -Z (nadir): 5.846074342750935e+18
      wing front: 4.498878619146209e+19
      wing back: 6.754133287649992e+19
      tumbling: 4.424760869884978e+19
      cold beam ram: 1.757755873538855e+20
    erosion_um:
      Kapton H:
        +X (ram): 5.267927747454723
        -X (wake): 1.169410556246215e-29
        +Y: 0.23162405580604775
        -Y (sun side): 0.1683378140307615
        +Z (zenith): 0.1740846435556153
        -Z (nadir): 0.175382230282528
        wing front: 1.3496635857438624
        wing back: 2.026239986294997
        tumbling: 1.327428260965493
        cold beam ram: 5.273267620616564
      polyethylene:
        +X (ram): 6.971224385798419
        -X (wake): 1.5475199694324913e-29
        +Y: 0.30651583385000325
        -Y (sun side): 0.22276704056737442
        +Z (zenith): 0.23037201163859766
        -Z (nadir): 0.23208915140721212
        wing front: 1.7860548118010449
        wing back: 2.6813909151970465
        tumbling: 1.7566300653443363
        cold beam ram: 6.978290817949255
      Mylar D:
        +X (ram): 5.267927747454723
        -X (wake): 1.169410556246215e-29
        +Y: 0.23162405580604775
        -Y (sun side): 0.1683378140307615
        +Z (zenith): 0.1740846435556153
        -Z (nadir): 0.175382230282528
        wing front: 1.3496635857438624
        wing back: 2.026239986294997
        tumbling: 1.327428260965493
        cold beam ram: 5.273267620616564
      FEP Teflon:
        +X (ram): 0.06497110888527492
        -X (wake): 1.4422730193703317e-31
        +Y: 0.0028566966882745885
        -Y (sun side): 0.0020761663730460584
        +Z (zenith): 0.0021470439371859217
        -Z (nadir): 0.0021630475068178455
        wing front: 0.016645850890840967
        wing back: 0.024990293164304962
        tumbling: 0.01637161521857441
        cold beam ram: 0.06503696732093762
    days_to_erode:
      Kapton H: 5200.09979507325
      polyethylene: 3929.5464446397345
      Mylar D: 5200.09979507325
      FEP Teflon: 421629.7131140474
  F140:
    atmosphere:
      rho: 4.688510899305556e-13
      n_O: 15981110069097.223
      T: 1021.5204845486112
    source: NRLMSIS output file eosat1_msis_track.csv
    speed_ratio: 7.458477045370485
    flux_cm2_s:
      +X (ram): 12270603812133.898
      -X (wake): 6.736154583031995e-11
      +Y: 587501346951.4563
      -Y (sun side): 458411417095.82965
      +Z (zenith): 465205814822.1995
      -Z (nadir): 467767687007.6823
      wing front: 3348176351651.7676
      wing back: 4115943907186.168
      tumbling: 3098935885065.7373
      cold beam ram: 12284289875885.424
    ratio_to_ram:
      +X (ram): 1.0
      -X (wake): 5.489668386465943e-24
      +Y: 0.04787876423575018
      -Y (sun side): 0.03735850526300306
      +Z (zenith): 0.037912218660517465
      -Z (nadir): 0.03812099992545811
      wing front: 0.2728615806453545
      wing back: 0.33543124447682676
      tumbling: 0.2525495837459381
      cold beam ram: 1.0011153537316553
    fluence_cm2:
      +X (ram): 1.1616924205853901e+21
      -X (wake): 0.006377306156084714
      +Y: 5.562039751966583e+19
      -Y (sun side): 4.339909240843006e+19
      +Z (zenith): 4.404233706549913e+19
      -Z (nadir): 4.42848766785409e+19
      wing front: 3.1698123010465746e+20
      wing back: 3.896679343362547e+20
      tumbling: 2.9338493725965156e+20
      cold beam ram: 1.1629881185617256e+21
    erosion_um:
      Kapton H:
        +X (ram): 34.850772617561695
        -X (wake): 1.9131918468254138e-22
        +Y: 1.6686119255899747
        -Y (sun side): 1.3019727722529015
        +Z (zenith): 1.3212701119649737
        -Z (nadir): 1.328546300356227
        wing front: 9.50943690313972
        wing back: 11.690038030087637
        tumbling: 8.801548117789546
        cold beam ram: 34.88964355685176
      polyethylene:
        +X (ram): 46.11918909723999
        -X (wake): 2.5317905439656314e-22
        +Y: 2.2081297815307335
        -Y (sun side): 1.7229439686146735
        +Z (zenith): 1.7484807815003156
        -Z (nadir): 1.7581096041380742
        wing front: 12.5841548351549
        wing back: 15.469816993149312
        tumbling: 11.647382009208167
        cold beam ram: 46.170628306900504
      Mylar D:
        +X (ram): 34.850772617561695
        -X (wake): 1.9131918468254138e-22
        +Y: 1.6686119255899747
        -Y (sun side): 1.3019727722529015
        +Z (zenith): 1.3212701119649737
        -Z (nadir): 1.328546300356227
        wing front: 9.50943690313972
        wing back: 11.690038030087637
        tumbling: 8.801548117789546
        cold beam ram: 34.88964355685176
      FEP Teflon:
        +X (ram): 0.4298261956165942
        -X (wake): 2.3596032777513435e-24
        +Y: 0.020579547082276353
        -Y (sun side): 0.016057664191119116
        +Z (zenith): 0.016295664714234673
        -Z (nadir): 0.01638540437106013
        wing front: 0.11728305513872322
        wing back: 0.14417713570441418
        tumbling: 0.10855242678607104
        cold beam ram: 0.43030560386783834
    days_to_erode:
      Kapton H: 786.0299196407478
      polyethylene: 593.9772692499353
      Mylar D: 786.0299196407478
      FEP Teflon: 63732.15564654714
  F200:
    atmosphere:
      rho: 1.1138495450694444e-12
      n_O: 37270199576388.89
      T: 1183.127625
    source: NRLMSIS output file eosat1_msis_track.csv
    speed_ratio: 6.930393594678882
    flux_cm2_s:
      +X (ram): 28616273605012.855
      -X (wake): 1.1009926773007235e-07
      +Y: 1432970034885.959
      -Y (sun side): 1156944790453.4832
      +Z (zenith): 1166055915620.8096
      -Z (nadir): 1171485382651.6704
      wing front: 8003791303153.733
      wing back: 9120470439047.477
      tumbling: 7237267566413.556
      cold beam ram: 28649085094702.547
    ratio_to_ram:
      +X (ram): 1.0
      -X (wake): 3.847435527412126e-21
      +Y: 0.05007535413817606
      -Y (sun side): 0.04042961031274231
      +Z (zenith): 0.04074799995679891
      -Z (nadir): 0.04093773350162739
      wing front: 0.2796936950502063
      wing back: 0.3187162159873185
      tumbling: 0.2529074073832509
      cold beam ram: 1.0011466024592366
    fluence_cm2:
      +X (ram): 2.709182747752661e+21
      -X (wake): 10.423405953955593
      +Y: 1.3566328551875142e+20
      -Y (sun side): 1.0953120275764453e+20
      +Z (zenith): 1.1039377848838578e+20
      -Z (nadir): 1.1090780133470506e+20
      wing front: 7.577413332852128e+20
      wing back: 8.63460473781854e+20
      tumbling: 6.851723848615572e+20
      cold beam ram: 2.7122891033537555e+21
    erosion_um:
      Kapton H:
        +X (ram): 81.27548243257982
        -X (wake): 3.1270217861866773e-19
        +Y: 4.069898565562541
        -Y (sun side): 3.2859360827293354
        +Z (zenith): 3.311813354651573
        -Z (nadir): 3.3272340400411515
        wing front: 22.73223999855638
        wing back: 25.903814213455615
        tumbling: 20.555171545846715
        cold beam ram: 81.36867310061265
      polyethylene:
        +X (ram): 107.55455508578065
        -X (wake): 4.1380921637203705e-19
        +Y: 5.38583243509443
        -Y (sun side): 4.348388749478487
        +Z (zenith): 4.382633005988915
        -Z (nadir): 4.403039712987791
        wing front: 30.082330931422945
        wing back: 34.2793808091396
        tumbling: 27.201343679003823
        cold beam ram: 107.6778774031441
      Mylar D:
        +X (ram): 81.27548243257982
        -X (wake): 3.1270217861866773e-19
        +Y: 4.069898565562541
        -Y (sun side): 3.2859360827293354
        +Z (zenith): 3.311813354651573
        -Z (nadir): 3.3272340400411515
        wing front: 22.73223999855638
        wing back: 25.903814213455615
        tumbling: 20.555171545846715
        cold beam ram: 81.36867310061265
      FEP Teflon:
        +X (ram): 1.0023976166684843
        -X (wake): 3.856660202963568e-21
        +Y: 0.050195415641938
        -Y (sun side): 0.04052654502032846
        +Z (zenith): 0.04084569804070273
        -Z (nadir): 0.041035886493840865
        wing front: 0.28036429331552865
        wing back: 0.31948037529928586
        tumbling: 0.2535137823987761
        cold beam ram: 1.0035469682408893
    days_to_erode:
      Kapton H: 337.0481377668086
      polyethylene: 254.6963257683692
      Mylar D: 337.0481377668086
      FEP Teflon: 27328.227386497998
forecast:
  predicted_f10.7:
    fluence_ram_cm2: 8.099159251549397e+20
    mean_f107: 108.9875
    source: table
    erosion_um:
      Kapton H: 24.297477754648185
      polyethylene: 32.15366222865111
      Mylar D: 24.297477754648185
      FEP Teflon: 0.2996688923073276
    curve:
    - month: 2026-08
      f107: 124.9
      ram_flux_m2_s: 1.2036031765167611e+17
      fluence_m2: 4.7478534504056675e+23
      fluence_cm2: 4.747853450405668e+19
    - month: 2026-09
      f107: 123.8
      ram_flux_m2_s: 1.1753942924021792e+17
      fluence_m2: 9.384431315644544e+23
      fluence_cm2: 9.384431315644544e+19
    - month: 2026-10
      f107: 122.9
      ram_flux_m2_s: 1.1528069471688403e+17
      fluence_m2: 1.3931908880141468e+24
      fluence_cm2: 1.393190888014147e+20
    - month: 2026-11
      f107: 123.0
      ram_flux_m2_s: 1.1552950544236758e+17
      fluence_m2: 1.8489201281326543e+24
      fluence_cm2: 1.8489201281326544e+20
    - month: 2026-12
      f107: 123.2
      ram_flux_m2_s: 1.1602873973705826e+17
      fluence_m2: 2.306618697773428e+24
      fluence_cm2: 2.306618697773428e+20
    - month: 2027-01
      f107: 122.9
      ram_flux_m2_s: 1.1528069471688403e+17
      fluence_m2: 2.7613664542231205e+24
      fluence_cm2: 2.7613664542231206e+20
    - month: 2027-02
      f107: 122.1
      ram_flux_m2_s: 1.1330941068109838e+17
      fluence_m2: 3.2083380865368494e+24
      fluence_cm2: 3.2083380865368497e+20
    - month: 2027-03
      f107: 120.8
      ram_flux_m2_s: 1.1017774029205099e+17
      fluence_m2: 3.642956218666903e+24
      fluence_cm2: 3.642956218666903e+20
    - month: 2027-04
      f107: 118.7
      ram_flux_m2_s: 1.0500627243315646e+17
      fluence_m2: 4.057174461533975e+24
      fluence_cm2: 4.0571744615339753e+20
    - month: 2027-05
      f107: 116.3
      ram_flux_m2_s: 9.91971296296029e+16
      fluence_m2: 4.44847737878387e+24
      fluence_cm2: 4.44847737878387e+20
    - month: 2027-06
      f107: 113.7
      ram_flux_m2_s: 9.326612936341038e+16
      fluence_m2: 4.8163842792837146e+24
      fluence_cm2: 4.8163842792837146e+20
    - month: 2027-07
      f107: 111.1
      ram_flux_m2_s: 8.768988275114285e+16
      fluence_m2: 5.162294559772148e+24
      fluence_cm2: 5.1622945597721484e+20
    - month: 2027-08
      f107: 108.5
      ram_flux_m2_s: 8.21371846546021e+16
      fluence_m2: 5.486301112079157e+24
      fluence_cm2: 5.4863011120791565e+20
    - month: 2027-09
      f107: 106.0
      ram_flux_m2_s: 7.692545498287667e+16
      fluence_m2: 5.78974895435011e+24
      fluence_cm2: 5.78974895435011e+20
    - month: 2027-10
      f107: 103.8
      ram_flux_m2_s: 7.261349838358064e+16
      fluence_m2: 6.07618742142382e+24
      fluence_cm2: 6.076187421423821e+20
    - month: 2027-11
      f107: 101.7
      ram_flux_m2_s: 6.872329616024567e+16
      fluence_m2: 6.347280207787141e+24
      fluence_cm2: 6.347280207787141e+20
    - month: 2027-12
      f107: 99.8
      ram_flux_m2_s: 6.534486592104486e+16
      fluence_m2: 6.605046100385887e+24
      fluence_cm2: 6.605046100385888e+20
    - month: 2028-01
      f107: 98.0
      ram_flux_m2_s: 6.200140473531338e+16
      fluence_m2: 6.849623041645278e+24
      fluence_cm2: 6.849623041645277e+20
    - month: 2028-02
      f107: 96.2
      ram_flux_m2_s: 5.882908670063948e+16
      fluence_m2: 7.08168613995329e+24
      fluence_cm2: 7.081686139953291e+20
    - month: 2028-03
      f107: 94.7
      ram_flux_m2_s: 5.6309886205941144e+16
      fluence_m2: 7.303811748069866e+24
      fluence_cm2: 7.303811748069866e+20
    - month: 2028-04
      f107: 93.1
      ram_flux_m2_s: 5.374157942838259e+16
      fluence_m2: 7.515806156441006e+24
      fluence_cm2: 7.515806156441007e+20
    - month: 2028-05
      f107: 91.6
      ram_flux_m2_s: 5.144032602451606e+16
      fluence_m2: 7.718722810509915e+24
      fluence_cm2: 7.718722810509916e+20
    - month: 2028-06
      f107: 90.1
      ram_flux_m2_s: 4.9237654667164744e+16
      fluence_m2: 7.912950586875479e+24
      fluence_cm2: 7.912950586875479e+20
    - month: 2028-07
      f107: 88.8
      ram_flux_m2_s: 4.720477214336123e+16
      fluence_m2: 8.099159251549397e+24
      fluence_cm2: 8.099159251549397e+20
  high75_f10.7:
    fluence_ram_cm2: 1.1452418931799409e+21
    mean_f107: 124.38333333333334
    source: table
    erosion_um:
      Kapton H: 34.35725679539822
      polyethylene: 45.46610315924365
      Mylar D: 34.35725679539822
      FEP Teflon: 0.423739500476578
    curve:
    - month: 2026-08
      f107: 135.3
      ram_flux_m2_s: 1.4913145212014854e+17
      fluence_m2: 5.8827883917835e+23
      fluence_cm2: 5.8827883917835e+19
    - month: 2026-09
      f107: 134.7
      ram_flux_m2_s: 1.4737957968037254e+17
      fluence_m2: 1.1696470671435156e+24
      fluence_cm2: 1.1696470671435157e+20
    - month: 2026-10
      f107: 134.3
      ram_flux_m2_s: 1.4622311726442467e+17
      fluence_m2: 1.7464533978164916e+24
      fluence_cm2: 1.7464533978164917e+20
    - month: 2026-11
      f107: 135.1
      ram_flux_m2_s: 1.4854519207264365e+17
      fluence_m2: 2.332419616985449e+24
      fluence_cm2: 2.332419616985449e+20
    - month: 2026-12
      f107: 135.7
      ram_flux_m2_s: 1.5031092545152493e+17
      fluence_m2: 2.9253511246140795e+24
      fluence_cm2: 2.9253511246140794e+20
    - month: 2027-01
      f107: 135.8
      ram_flux_m2_s: 1.5060724905169334e+17
      fluence_m2: 3.519451539948294e+24
      fluence_cm2: 3.5194515399482946e+20
    - month: 2027-02
      f107: 135.7
      ram_flux_m2_s: 1.5031092545152493e+17
      fluence_m2: 4.1123830475769243e+24
      fluence_cm2: 4.112383047576924e+20
    - month: 2027-03
      f107: 135.4
      ram_flux_m2_s: 1.494254495850386e+17
      fluence_m2: 4.701821618555026e+24
      fluence_cm2: 4.701821618555026e+20
    - month: 2027-04
      f107: 134.3
      ram_flux_m2_s: 1.4622311726442467e+17
      fluence_m2: 5.278627949228002e+24
      fluence_cm2: 5.278627949228002e+20
    - month: 2027-05
      f107: 132.9
      ram_flux_m2_s: 1.4224652254273272e+17
      fluence_m2: 5.83974780670232e+24
      fluence_cm2: 5.83974780670232e+20
    - month: 2027-06
      f107: 130.8
      ram_flux_m2_s: 1.3648355702357056e+17
      fluence_m2: 6.378134494093198e+24
      fluence_cm2: 6.378134494093198e+20
    - month: 2027-07
      f107: 128.5
      ram_flux_m2_s: 1.3007453601756926e+17
      fluence_m2: 6.891239516321704e+24
      fluence_cm2: 6.891239516321704e+20
    - month: 2027-08
      f107: 126.0
      ram_flux_m2_s: 1.2324893418743549e+17
      fluence_m2: 7.37741958701088e+24
      fluence_cm2: 7.37741958701088e+20
    - month: 2027-09
      f107: 123.5
      ram_flux_m2_s: 1.1678164073285082e+17
      fluence_m2: 7.838088125209757e+24
      fluence_cm2: 7.838088125209758e+20
    - month: 2027-10
      f107: 121.4
      ram_flux_m2_s: 1.1161221966807018e+17
      fluence_m2: 8.278364848134393e+24
      fluence_cm2: 8.278364848134394e+20
    - month: 2027-11
      f107: 119.4
      ram_flux_m2_s: 1.0676384981617842e+17
      fluence_m2: 8.699516206504273e+24
      fluence_cm2: 8.699516206504274e+20
    - month: 2027-12
      f107: 117.5
      ram_flux_m2_s: 1.0206036104843635e+17
      fluence_m2: 9.102113712732039e+24
      fluence_cm2: 9.10211371273204e+20
    - month: 2028-01
      f107: 115.6
      ram_flux_m2_s: 9.756416748333998e+16
      fluence_m2: 9.486975084203571e+24
      fluence_cm2: 9.486975084203572e+20
    - month: 2028-02
      f107: 113.4
      ram_flux_m2_s: 9.260502581644008e+16
      fluence_m2: 9.852274129541682e+24
      fluence_cm2: 9.852274129541683e+20
    - month: 2028-03
      f107: 111.5
      ram_flux_m2_s: 8.852554170347995e+16
      fluence_m2: 1.02014808338994e+25
      fluence_cm2: 1.0201480833899401e+21
    - month: 2028-04
      f107: 109.7
      ram_flux_m2_s: 8.476285384464656e+16
      fluence_m2: 1.0535844863460378e+25
      fluence_cm2: 1.0535844863460379e+21
    - month: 2028-05
      f107: 108.0
      ram_flux_m2_s: 8.106731727468197e+16
      fluence_m2: 1.0855631109913816e+25
      fluence_cm2: 1.0855631109913817e+21
    - month: 2028-06
      f107: 106.2
      ram_flux_m2_s: 7.732993114335608e+16
      fluence_m2: 1.1160674489295013e+25
      fluence_cm2: 1.1160674489295013e+21
    - month: 2028-07
      f107: 104.5
      ram_flux_m2_s: 7.3958588106674e+16
      fluence_m2: 1.145241893179941e+25
      fluence_cm2: 1.1452418931799409e+21
  low75_f10.7:
    fluence_ram_cm2: 5.3138340294282006e+20
    mean_f107: 93.40833333333335
    source: table
    erosion_um:
      Kapton H: 15.941502088284599
      polyethylene: 21.095921096829958
      Mylar D: 15.941502088284599
      FEP Teflon: 0.19661185908884335
    curve:
    - month: 2026-08
      f107: 112.2
      ram_flux_m2_s: 9.000716098660814e+16
      fluence_m2: 3.5505124794387315e+23
      fluence_cm2: 3.5505124794387317e+19
    - month: 2026-09
      f107: 110.1
      ram_flux_m2_s: 8.563509850059646e+16
      fluence_m2: 6.92856020999176e+23
      fluence_cm2: 6.92856020999176e+19
    - month: 2026-10
      f107: 108.2
      ram_flux_m2_s: 8.149358101434227e+16
      fluence_m2: 1.0143237500264519e+24
      fluence_cm2: 1.014323750026452e+20
    - month: 2026-11
      f107: 107.4
      ram_flux_m2_s: 7.980186288006203e+16
      fluence_m2: 1.3291181585294327e+24
      fluence_cm2: 1.3291181585294328e+20
    - month: 2026-12
      f107: 106.6
      ram_flux_m2_s: 7.814527763421115e+16
      fluence_m2: 1.6373778352131054e+24
      fluence_cm2: 1.6373778352131054e+20
    - month: 2027-01
      f107: 105.5
      ram_flux_m2_s: 7.592350013218966e+16
      fluence_m2: 1.936873266184554e+24
      fluence_cm2: 1.936873266184554e+20
    - month: 2027-02
      f107: 103.9
      ram_flux_m2_s: 7.280414519080418e+16
      fluence_m2: 2.224063777718719e+24
      fluence_cm2: 2.2240637777187193e+20
    - month: 2027-03
      f107: 102.1
      ram_flux_m2_s: 6.94478599717821e+16
      fluence_m2: 2.498014750949408e+24
      fluence_cm2: 2.498014750949408e+20
    - month: 2027-04
      f107: 99.9
      ram_flux_m2_s: 6.553581511308625e+16
      fluence_m2: 2.7565338808259995e+24
      fluence_cm2: 2.7565338808259995e+20
    - month: 2027-05
      f107: 97.6
      ram_flux_m2_s: 6.128197082047251e+16
      fluence_m2: 2.9982728711215175e+24
      fluence_cm2: 2.998272871121518e+20
    - month: 2027-06
      f107: 95.0
      ram_flux_m2_s: 5.680494088323204e+16
      fluence_m2: 3.2223513214236027e+24
      fluence_cm2: 3.2223513214236026e+20
    - month: 2027-07
      f107: 92.6
      ram_flux_m2_s: 5.296327290803163e+16
      fluence_m2: 3.431275544063915e+24
      fluence_cm2: 3.431275544063915e+20
    - month: 2027-08
      f107: 90.2
      ram_flux_m2_s: 4.938151811947586e+16
      fluence_m2: 3.6260708185898115e+24
      fluence_cm2: 3.6260708185898117e+20
    - month: 2027-09
      f107: 88.1
      ram_flux_m2_s: 4.613637716385072e+16
      fluence_m2: 3.8080649855880534e+24
      fluence_cm2: 3.8080649855880534e+20
    - month: 2027-10
      f107: 86.4
      ram_flux_m2_s: 4.3641335613329496e+16
      fluence_m2: 3.9802169621819544e+24
      fluence_cm2: 3.980216962181955e+20
    - month: 2027-11
      f107: 84.9
      ram_flux_m2_s: 4.155216977398887e+16
      fluence_m2: 4.1441278062894086e+24
      fluence_cm2: 4.144127806289409e+20
    - month: 2027-12
      f107: 83.9
      ram_flux_m2_s: 4.021527803608328e+16
      fluence_m2: 4.3027650135583464e+24
      fluence_cm2: 4.3027650135583464e+20
    - month: 2028-01
      f107: 83.1
      ram_flux_m2_s: 3.917681416854414e+16
      fluence_m2: 4.4573057924090027e+24
      fluence_cm2: 4.457305792409003e+20
    - month: 2028-02
      f107: 82.5
      ram_flux_m2_s: 3.841560987315751e+16
      fluence_m2: 4.608843848675647e+24
      fluence_cm2: 4.608843848675647e+20
    - month: 2028-03
      f107: 81.9
      ram_flux_m2_s: 3.766920207177194e+16
      fluence_m2: 4.7574375500881657e+24
      fluence_cm2: 4.757437550088166e+20
    - month: 2028-04
      f107: 81.2
      ram_flux_m2_s: 3.681671052684161e+16
      fluence_m2: 4.902668428103397e+24
      fluence_cm2: 4.9026684281033975e+20
    - month: 2028-05
      f107: 80.4
      ram_flux_m2_s: 3.586604266338401e+16
      fluence_m2: 5.044149206597648e+24
      fluence_cm2: 5.0441492065976484e+20
    - month: 2028-06
      f107: 79.5
      ram_flux_m2_s: 3.475171445886952e+16
      fluence_m2: 5.181234294623551e+24
      fluence_cm2: 5.181234294623551e+20
    - month: 2028-07
      f107: 78.6
      ram_flux_m2_s: 3.361465632485357e+16
      fluence_m2: 5.3138340294282e+24
      fluence_cm2: 5.3138340294282006e+20
cira_check:
  n_O_m3: 19252373666680.324
  ram_flux_cm2_s: 14795977115215.902
  ratio_to_model: 1.2058067672745465
```

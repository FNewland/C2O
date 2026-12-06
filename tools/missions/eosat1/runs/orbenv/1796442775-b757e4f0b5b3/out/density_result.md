# EOSAT-1 neutral density at the operating altitude for three solar-activity cases

## Density, temperature and composition

| Height (km) | F10.7 (sfu) | Density (kg/m³) | Scale height (km) | Temperature (K) | O number density (m⁻³) | O mass fraction |
|---|---|---|---|---|---|---|
| 400 | 70 | 8.195e-13 | 46.5 | 775 | 2.772e+13 | 0.899 |
| 505.8 | 70 | 9.902e-14 | 54.6 | 775 | 3.137e+12 | 0.844 |
| 513 | 70 | 8.686e-14 | 55.4 | 775 | 2.716e+12 | 0.834 |
| 700 | 70 | 6.818e-15 | 112.6 | 775 | 7.542e+10 | 0.304 |
| 400 | 140 | 3.388e-12 | 58.5 | 1034 | 1.101e+14 | 0.863 |
| 505.8 | 140 | 6.175e-13 | 65.7 | 1036 | 2.111e+13 | 0.909 |
| 513 | 140 | 5.536e-13 | 66.2 | 1036 | 1.893e+13 | 0.909 |
| 700 | 140 | 4.311e-14 | 83.7 | 1037 | 1.246e+12 | 0.774 |
| 400 | 200 | 6.906e-12 | 66.0 | 1199 | 2.162e+14 | 0.832 |
| 505.8 | 200 | 1.532e-12 | 74.2 | 1202 | 5.18e+13 | 0.899 |
| 513 | 200 | 1.391e-12 | 74.7 | 1202 | 4.712e+13 | 0.901 |
| 700 | 200 | 1.377e-13 | 88.0 | 1202 | 4.494e+12 | 0.871 |

## Mean density along the track

| F10.7 (sfu) | Track mean (kg/m³) | Global mean at mean height (kg/m³) | Ratio | Source |
|---|---|---|---|---|
| 70 | 7.623e-14 | 9.909e-14 | 0.769 | NRLMSIS output file eosat1_msis_track.csv |
| 140 | 4.689e-13 | 6.178e-13 | 0.759 | NRLMSIS output file eosat1_msis_track.csv |
| 200 | 1.114e-12 | 1.533e-12 | 0.727 | NRLMSIS output file eosat1_msis_track.csv |

## Checks

- **pass** density at 513 km, F10.7 140, reproduces the reference: 5.536e-13 vs 5.536e-13 kg/m3 (-0.01 %, tol 0.1 %)
- **pass** density at 505.8 km, F10.7 70, reproduces the reference: 9.902e-14 vs 9.902e-14 kg/m3 (+0.00 %, tol 0.1 %)
- **pass** density at 505.8 km, F10.7 200, reproduces the reference: 1.532e-12 vs 1.532e-12 kg/m3 (+0.00 %, tol 0.1 %)

## Result

```yaml
model: table
points:
- h_km: 400.0
  f107: 70.0
  rho_kg_m3: 8.194857058499996e-13
  scale_height_km: 46.4864547797541
  T_K: 774.98870917
  n_O_m3: 27724005313000.0
  O_number_fraction: 0.8471136422407127
  O_mass_fraction: 0.8988887738714539
  He_number_fraction: 0.09503344194916173
  ratio_to_spacecdf: 1.0465051807066184
  ratio_to_cira72: 0.21999616264429517
- h_km: 505.8
  f107: 70.0
  rho_kg_m3: 9.902391420576814e-14
  scale_height_km: 54.57011908704855
  T_K: 775.2705062802
  n_O_m3: 3137312166372.5312
  O_number_fraction: 0.5988669641585028
  O_mass_fraction: 0.8444583792418473
  He_number_fraction: 0.3315811759580663
  ratio_to_spacecdf: 1.0582349215724147
  ratio_to_cira72: 0.15565460923975802
- h_km: 513.0
  f107: 70.0
  rho_kg_m3: 8.686113157755104e-14
  scale_height_km: 55.368517534843285
  T_K: 775.275453897
  n_O_m3: 2715832643149.9155
  O_number_fraction: 0.5738909200661375
  O_mass_fraction: 0.8337517618431857
  He_number_fraction: 0.35307202786571806
  ratio_to_spacecdf: 1.0585600087864528
  ratio_to_cira72: 0.15284166994253967
- h_km: 700.0
  f107: 70.0
  rho_kg_m3: 6.818373961100015e-15
  scale_height_km: 112.60735240096784
  T_K: 775.30805581
  n_O_m3: 75422719612.99988
  O_number_fraction: 0.08384961957668947
  O_mass_fraction: 0.3040460844107499
  He_number_fraction: 0.699323444512896
  ratio_to_spacecdf: 1.0415516635350646
  ratio_to_cira72: 0.18866557723021626
- h_km: 400.0
  f107: 140.0
  rho_kg_m3: 3.387918763199996e-12
  scale_height_km: 58.47333766743615
  T_K: 1034.4199463
  n_O_m3: 110066755480000.36
  O_number_fraction: 0.8819954469858463
  O_mass_fraction: 0.8631735974284487
  He_number_fraction: 0.03222870844771465
  ratio_to_spacecdf: 1.0273844498615983
  ratio_to_cira72: 0.909508392805368
- h_km: 505.8
  f107: 140.0
  rho_kg_m3: 6.17452436893282e-13
  scale_height_km: 65.69385835029279
  T_K: 1036.186871638
  n_O_m3: 21113548040077.09
  O_number_fraction: 0.8471992499282899
  O_mass_fraction: 0.9092670878936282
  He_number_fraction: 0.10399932103720375
  ratio_to_spacecdf: 1.0351791330667715
  ratio_to_cira72: 0.9705667419796034
- h_km: 513.0
  f107: 140.0
  rho_kg_m3: 5.535550068066367e-13
  scale_height_km: 66.15648731014939
  T_K: 1036.22511616
  n_O_m3: 18926431321787.664
  O_number_fraction: 0.8404986838518638
  O_mass_fraction: 0.9092495672914332
  He_number_fraction: 0.11177882711449981
  ratio_to_spacecdf: 1.0356208447555406
  ratio_to_cira72: 0.9740406336963547
- h_km: 700.0
  f107: 140.0
  rho_kg_m3: 4.311340621500003e-14
  scale_height_km: 83.7112414802573
  T_K: 1036.5086954
  n_O_m3: 1245788649700.0002
  O_number_fraction: 0.48368427632823485
  O_mass_fraction: 0.7744994540902641
  He_number_fraction: 0.4682235360259779
  ratio_to_spacecdf: 1.0437880875025123
  ratio_to_cira72: 1.192955346292198
- h_km: 400.0
  f107: 200.0
  rho_kg_m3: 6.905809803300003e-12
  scale_height_km: 66.04802385910787
  T_K: 1198.7129575
  n_O_m3: 216221751340000.22
  O_number_fraction: 0.8715044701087966
  O_mass_fraction: 0.8318867486337792
  He_number_fraction: 0.01825007528089812
  ratio_to_spacecdf: 1.0209738366096195
  ratio_to_cira72: 1.8539086720268463
- h_km: 505.8
  f107: 200.0
  rho_kg_m3: 1.5320509810201978e-12
  scale_height_km: 74.2186727432948
  T_K: 1201.571171924
  n_O_m3: 51795950201926.17
  O_number_fraction: 0.8819699118121992
  O_mass_fraction: 0.8987801777592029
  He_number_fraction: 0.052651224091529385
  ratio_to_spacecdf: 1.026779566222271
  ratio_to_cira72: 2.4082142046067077
- h_km: 513.0
  f107: 200.0
  rho_kg_m3: 1.390817629659274e-12
  scale_height_km: 74.70462609084134
  T_K: 1201.63630997
  n_O_m3: 47123215385575.055
  O_number_fraction: 0.8799639981204485
  O_mass_fraction: 0.9007839376307463
  He_number_fraction: 0.05629351011647945
  ratio_to_spacecdf: 1.027141288352277
  ratio_to_cira72: 2.447295876094566
- h_km: 700.0
  f107: 200.0
  rho_kg_m3: 1.377047182499999e-13
  scale_height_km: 88.01488864626292
  T_K: 1202.1355899
  n_O_m3: 4493921828899.995
  O_number_fraction: 0.7037415199561561
  O_mass_fraction: 0.8712999186800361
  He_number_fraction: 0.24957316651420217
  ratio_to_spacecdf: 1.0354969426899503
  ratio_to_cira72: 3.8103131779192005
track:
  mean_h_km: 505.76147086101787
  v_rel_mean_m_s: 7685.274227158277
  F70:
    rho: 7.623406515277777e-14
    n_O: 2415555410694.4443
    T: 764.9914764930555
    global_mean_at_mean_h: 9.909396665570173e-14
    ratio: 0.7693108644812875
  F140:
    rho: 4.688510899305556e-13
    n_O: 15981110069097.223
    T: 1021.5204845486112
    global_mean_at_mean_h: 6.178149575996086e-13
    ratio: 0.7588859482330744
  F200:
    rho: 1.1138495450694444e-12
    n_O: 37270199576388.89
    T: 1183.127625
    global_mean_at_mean_h: 1.532847096257881e-12
    ratio: 0.7266540464399028
```

# EOSAT-1 S-band downlink rate ladder (books/S8 NUMBERS N2, Ch. 3 WE 3.3)

| Elevation (deg) | Station | Slant range (km) | SAFE 1 kbit/s (dB) | LOW 16 kbit/s (dB) | HIGH 128 kbit/s (dB) |
|---|---|---|---|---|---|
| 5 | Iqaluit | 2110.8 | 50.05 | 38.00 | 27.47 |
| 5 | Troll | 2110.8 | 48.55 | 36.50 | 25.97 |
| 5 | Svalbard | 2110.8 | 51.55 | 39.50 | 28.97 |
| 5 | Inuvik | 2110.8 | 52.05 | 40.00 | 29.47 |
| 5 | O'Higgins | 2110.8 | 50.05 | 38.00 | 27.47 |
| 10 | Iqaluit | 1726.3 | 54.22 | 42.18 | 31.65 |
| 10 | Troll | 1726.3 | 52.72 | 40.68 | 30.15 |
| 10 | Svalbard | 1726.3 | 55.72 | 43.68 | 33.15 |
| 10 | Inuvik | 1726.3 | 56.22 | 44.18 | 33.65 |
| 10 | O'Higgins | 1726.3 | 54.22 | 42.18 | 31.65 |
| 30 | Iqaluit | 931.2 | 61.02 | 48.98 | 38.45 |
| 30 | Troll | 931.2 | 59.52 | 47.48 | 36.95 |
| 30 | Svalbard | 931.2 | 62.52 | 50.48 | 39.95 |
| 30 | Inuvik | 931.2 | 63.02 | 50.98 | 40.45 |
| 30 | O'Higgins | 931.2 | 61.02 | 48.98 | 38.45 |
| 90 | Iqaluit | 513.0 | 66.20 | 54.16 | 43.63 |
| 90 | Troll | 513.0 | 64.70 | 52.66 | 42.13 |
| 90 | Svalbard | 513.0 | 67.70 | 55.66 | 45.13 |
| 90 | Inuvik | 513.0 | 68.20 | 56.16 | 45.63 |
| 90 | O'Higgins | 513.0 | 66.20 | 54.16 | 43.63 |

| Design-control table: Troll, HIGH, 5 deg | Value | Unit |
|---|---|---|
| EIRP | +6.00 | dBW |
| Slant range | 2110.8 | km |
| Free-space path loss | -165.79 | dB |
| Atmospheric loss | -2.87 | dB |
| Polarisation loss | -0.30 | dB |
| Pointing loss | -0.00 | dB |
| Implementation loss | -2.00 | dB |
| Receive G/T | +17.00 | dB/K |
| Boltzmann's constant (-k) | +228.60 | dBW/(K Hz) |
| C/N0 | +80.65 | dB-Hz |
| Data rate | -51.07 | dB-Hz |
| Eb/N0 | +29.57 | dB |
| Required Eb/N0 (after coding gain) | -3.60 | dB |
| Margin | +25.97 | dB |

## Methods used

- `geometry`: benchmarked (see VALIDATION.md)
- `fspl`: benchmarked (see VALIDATION.md)
- `budget`: benchmarked (see VALIDATION.md)
- `atm_cosec`: benchmarked (see VALIDATION.md)
- `occupied_bw`: benchmarked (see VALIDATION.md)

## Checks

- **pass** every station, rung and elevation keeps at least 3 dB: worst 25.97 dB (Troll, HIGH, 5.00 deg)

## Result

```yaml
link:
  name: S-band downlink
  direction: downlink
  freq_mhz: 2200.0
  tx_power_dbw: 3.0
  tx_gain_dbi: 3.0
  eirp_dbw: 6.0
  alt_km: 513.0
  earth_radius_km: 6371.0
  k_dbw: -228.59916717321767
  atmosphere: cosec
sources:
  alt_m: orbit.yaml:altitude_km (blob 3c54c94fef)
  r_earth_m: orbit.yaml:earth_radius_km (blob 3c54c94fef)
  g_t.Iqaluit: planning/ground_stations.yaml:ground_stations[0].g_t_db (blob 4098efbca4)
  g_t.Troll: planning/ground_stations.yaml:ground_stations[1].g_t_db (blob 4098efbca4)
  g_t.Svalbard: planning/ground_stations.yaml:ground_stations[2].g_t_db (blob 4098efbca4)
  g_t.Inuvik: planning/ground_stations.yaml:ground_stations[3].g_t_db (blob 4098efbca4)
  g_t.O'Higgins: planning/ground_stations.yaml:ground_stations[4].g_t_db (blob 4098efbca4)
  subsystems/ttc.yaml:pa_ref_power_w: subsystems/ttc.yaml:pa_ref_power_w (blob 79958acc3e)
  subsystems/ttc.yaml:dl_freq_mhz: subsystems/ttc.yaml:dl_freq_mhz (blob 79958acc3e)
  subsystems/ttc.yaml:eirp_dbw: subsystems/ttc.yaml:eirp_dbw (blob 79958acc3e)
  subsystems/ttc.yaml:sc_gain_dbi: subsystems/ttc.yaml:sc_gain_dbi (blob 79958acc3e)
  subsystems/ttc.yaml:atmospheric_loss_db: subsystems/ttc.yaml:atmospheric_loss_db
    (blob 79958acc3e)
  subsystems/ttc.yaml:polarization_loss_db: subsystems/ttc.yaml:polarization_loss_db
    (blob 79958acc3e)
  subsystems/ttc.yaml:implementation_loss_db: subsystems/ttc.yaml:implementation_loss_db
    (blob 79958acc3e)
  subsystems/ttc.yaml:required_eb_n0_db: subsystems/ttc.yaml:required_eb_n0_db (blob
    79958acc3e)
  tier.SAFE: subsystems/ttc.yaml:tm_rate_tiers[0].bps (blob 79958acc3e)
  tier.LOW: subsystems/ttc.yaml:tm_rate_tiers[1].bps (blob 79958acc3e)
  tier.HIGH: subsystems/ttc.yaml:tm_rate_tiers[2].bps (blob 79958acc3e)
margins:
  '5.0':
    Iqaluit:
      SAFE:
        margin_db: 50.04539535958789
        cn0_dbhz: 82.1453953595879
        ebn0_db: 52.145395359587894
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      LOW:
        margin_db: 38.00419553302864
        cn0_dbhz: 82.1453953595879
        ebn0_db: 40.104195533028644
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      HIGH:
        margin_db: 27.473295663109205
        cn0_dbhz: 82.1453953595879
        ebn0_db: 31.073295663109207
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
    Troll:
      SAFE:
        margin_db: 48.54539535958789
        cn0_dbhz: 80.6453953595879
        ebn0_db: 50.645395359587894
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      LOW:
        margin_db: 36.50419553302864
        cn0_dbhz: 80.6453953595879
        ebn0_db: 38.604195533028644
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      HIGH:
        margin_db: 25.973295663109205
        cn0_dbhz: 80.6453953595879
        ebn0_db: 29.573295663109207
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
    Svalbard:
      SAFE:
        margin_db: 51.54539535958789
        cn0_dbhz: 83.6453953595879
        ebn0_db: 53.645395359587894
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      LOW:
        margin_db: 39.50419553302864
        cn0_dbhz: 83.6453953595879
        ebn0_db: 41.604195533028644
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      HIGH:
        margin_db: 28.973295663109205
        cn0_dbhz: 83.6453953595879
        ebn0_db: 32.57329566310921
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
    Inuvik:
      SAFE:
        margin_db: 52.04539535958789
        cn0_dbhz: 84.1453953595879
        ebn0_db: 54.145395359587894
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      LOW:
        margin_db: 40.00419553302864
        cn0_dbhz: 84.1453953595879
        ebn0_db: 42.104195533028644
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      HIGH:
        margin_db: 29.473295663109205
        cn0_dbhz: 84.1453953595879
        ebn0_db: 33.07329566310921
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
    O'Higgins:
      SAFE:
        margin_db: 50.04539535958789
        cn0_dbhz: 82.1453953595879
        ebn0_db: 52.145395359587894
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      LOW:
        margin_db: 38.00419553302864
        cn0_dbhz: 82.1453953595879
        ebn0_db: 40.104195533028644
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
      HIGH:
        margin_db: 27.473295663109205
        cn0_dbhz: 82.1453953595879
        ebn0_db: 31.073295663109207
        range_km: 2110.840086596313
        fspl_db: 165.7853435022123
        atm_db: 2.8684283114174636
  '10.0':
    Iqaluit:
      SAFE:
        margin_db: 54.220869109221944
        cn0_dbhz: 86.32086910922195
        ebn0_db: 56.320869109221945
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      LOW:
        margin_db: 42.179669282662694
        cn0_dbhz: 86.32086910922195
        ebn0_db: 44.279669282662695
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      HIGH:
        margin_db: 31.648769412743256
        cn0_dbhz: 86.32086910922195
        ebn0_db: 35.24876941274326
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
    Troll:
      SAFE:
        margin_db: 52.720869109221944
        cn0_dbhz: 84.82086910922195
        ebn0_db: 54.820869109221945
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      LOW:
        margin_db: 40.679669282662694
        cn0_dbhz: 84.82086910922195
        ebn0_db: 42.779669282662695
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      HIGH:
        margin_db: 30.148769412743256
        cn0_dbhz: 84.82086910922195
        ebn0_db: 33.74876941274326
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
    Svalbard:
      SAFE:
        margin_db: 55.720869109221944
        cn0_dbhz: 87.82086910922195
        ebn0_db: 57.820869109221945
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      LOW:
        margin_db: 43.679669282662694
        cn0_dbhz: 87.82086910922195
        ebn0_db: 45.779669282662695
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      HIGH:
        margin_db: 33.148769412743256
        cn0_dbhz: 87.82086910922195
        ebn0_db: 36.74876941274326
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
    Inuvik:
      SAFE:
        margin_db: 56.220869109221944
        cn0_dbhz: 88.32086910922195
        ebn0_db: 58.320869109221945
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      LOW:
        margin_db: 44.179669282662694
        cn0_dbhz: 88.32086910922195
        ebn0_db: 46.279669282662695
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      HIGH:
        margin_db: 33.648769412743256
        cn0_dbhz: 88.32086910922195
        ebn0_db: 37.24876941274326
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
    O'Higgins:
      SAFE:
        margin_db: 54.220869109221944
        cn0_dbhz: 86.32086910922195
        ebn0_db: 56.320869109221945
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      LOW:
        margin_db: 42.179669282662694
        cn0_dbhz: 86.32086910922195
        ebn0_db: 44.279669282662695
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
      HIGH:
        margin_db: 31.648769412743256
        cn0_dbhz: 86.32086910922195
        ebn0_db: 35.24876941274326
        range_km: 1726.308584762581
        fspl_db: 164.0386054432098
        atm_db: 1.4396926207859084
  '30.0':
    Iqaluit:
      SAFE:
        margin_db: 61.02206378352445
        cn0_dbhz: 93.12206378352445
        ebn0_db: 63.12206378352445
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      LOW:
        margin_db: 48.9808639569652
        cn0_dbhz: 93.12206378352445
        ebn0_db: 51.0808639569652
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      HIGH:
        margin_db: 38.449964087045764
        cn0_dbhz: 93.12206378352445
        ebn0_db: 42.049964087045765
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
    Troll:
      SAFE:
        margin_db: 59.52206378352445
        cn0_dbhz: 91.62206378352445
        ebn0_db: 61.62206378352445
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      LOW:
        margin_db: 47.4808639569652
        cn0_dbhz: 91.62206378352445
        ebn0_db: 49.5808639569652
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      HIGH:
        margin_db: 36.949964087045764
        cn0_dbhz: 91.62206378352445
        ebn0_db: 40.549964087045765
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
    Svalbard:
      SAFE:
        margin_db: 62.52206378352445
        cn0_dbhz: 94.62206378352445
        ebn0_db: 64.62206378352445
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      LOW:
        margin_db: 50.4808639569652
        cn0_dbhz: 94.62206378352445
        ebn0_db: 52.5808639569652
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      HIGH:
        margin_db: 39.949964087045764
        cn0_dbhz: 94.62206378352445
        ebn0_db: 43.549964087045765
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
    Inuvik:
      SAFE:
        margin_db: 63.02206378352445
        cn0_dbhz: 95.12206378352445
        ebn0_db: 65.12206378352445
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      LOW:
        margin_db: 50.9808639569652
        cn0_dbhz: 95.12206378352445
        ebn0_db: 53.0808639569652
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      HIGH:
        margin_db: 40.449964087045764
        cn0_dbhz: 95.12206378352445
        ebn0_db: 44.049964087045765
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
    O'Higgins:
      SAFE:
        margin_db: 61.02206378352445
        cn0_dbhz: 93.12206378352445
        ebn0_db: 63.12206378352445
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      LOW:
        margin_db: 48.9808639569652
        cn0_dbhz: 93.12206378352445
        ebn0_db: 51.0808639569652
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
      HIGH:
        margin_db: 38.449964087045764
        cn0_dbhz: 93.12206378352445
        ebn0_db: 42.049964087045765
        range_km: 931.2007724633082
        fspl_db: 158.6771033896932
        atm_db: 0.5
  '90.0':
    Iqaluit:
      SAFE:
        margin_db: 66.20058303265384
        cn0_dbhz: 98.30058303265383
        ebn0_db: 68.30058303265383
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      LOW:
        margin_db: 54.15938320609458
        cn0_dbhz: 98.30058303265383
        ebn0_db: 56.25938320609458
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      HIGH:
        margin_db: 43.628483336175144
        cn0_dbhz: 98.30058303265383
        ebn0_db: 47.228483336175145
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
    Troll:
      SAFE:
        margin_db: 64.70058303265384
        cn0_dbhz: 96.80058303265383
        ebn0_db: 66.80058303265383
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      LOW:
        margin_db: 52.65938320609458
        cn0_dbhz: 96.80058303265383
        ebn0_db: 54.75938320609458
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      HIGH:
        margin_db: 42.128483336175144
        cn0_dbhz: 96.80058303265383
        ebn0_db: 45.728483336175145
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
    Svalbard:
      SAFE:
        margin_db: 67.70058303265384
        cn0_dbhz: 99.80058303265383
        ebn0_db: 69.80058303265383
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      LOW:
        margin_db: 55.65938320609458
        cn0_dbhz: 99.80058303265383
        ebn0_db: 57.75938320609458
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      HIGH:
        margin_db: 45.128483336175144
        cn0_dbhz: 99.80058303265383
        ebn0_db: 48.728483336175145
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
    Inuvik:
      SAFE:
        margin_db: 68.20058303265384
        cn0_dbhz: 100.30058303265383
        ebn0_db: 70.30058303265383
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      LOW:
        margin_db: 56.15938320609458
        cn0_dbhz: 100.30058303265383
        ebn0_db: 58.25938320609458
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      HIGH:
        margin_db: 45.628483336175144
        cn0_dbhz: 100.30058303265383
        ebn0_db: 49.228483336175145
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
    O'Higgins:
      SAFE:
        margin_db: 66.20058303265384
        cn0_dbhz: 98.30058303265383
        ebn0_db: 68.30058303265383
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      LOW:
        margin_db: 54.15938320609458
        cn0_dbhz: 98.30058303265383
        ebn0_db: 56.25938320609458
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
      HIGH:
        margin_db: 43.628483336175144
        cn0_dbhz: 98.30058303265383
        ebn0_db: 47.228483336175145
        range_km: 513.0
        fspl_db: 153.49858414056382
        atm_db: 0.5
design_table:
  station: Troll
  tier: HIGH
  elevation_deg: 5.0
  range_km: 2110.840086596313
  eirp_dbw: 6.0
  fspl_db: 165.7853435022123
  atm_db: 2.8684283114174636
  pol_db: 0.3
  pointing_db: 0.0
  impl_db: 2.0
  other_db: 0.0
  gt_dbk: 17.0
  k_dbw: -228.59916717321767
  cn0_dbhz: 80.6453953595879
  rate_dbhz: 51.07209969647869
  ebn0_db: 29.573295663109207
  required_ebn0_db: 3.5999999999999996
  margin_db: 25.973295663109205
  margin_cn0_route_db: 25.973295663109205
  received_isotropic_dbw: -162.95377181362977
minimum_over_elevation:
  Iqaluit:
    SAFE:
      elevation_deg: 5.0
      margin_db: 50.04539535958789
    LOW:
      elevation_deg: 5.0
      margin_db: 38.00419553302864
    HIGH:
      elevation_deg: 5.0
      margin_db: 27.473295663109205
  Troll:
    SAFE:
      elevation_deg: 5.0
      margin_db: 48.54539535958789
    LOW:
      elevation_deg: 5.0
      margin_db: 36.50419553302864
    HIGH:
      elevation_deg: 5.0
      margin_db: 25.973295663109205
  Svalbard:
    SAFE:
      elevation_deg: 5.0
      margin_db: 51.54539535958789
    LOW:
      elevation_deg: 5.0
      margin_db: 39.50419553302864
    HIGH:
      elevation_deg: 5.0
      margin_db: 28.973295663109205
  Inuvik:
    SAFE:
      elevation_deg: 5.0
      margin_db: 52.04539535958789
    LOW:
      elevation_deg: 5.0
      margin_db: 40.00419553302864
    HIGH:
      elevation_deg: 5.0
      margin_db: 29.473295663109205
  O'Higgins:
    SAFE:
      elevation_deg: 5.0
      margin_db: 50.04539535958789
    LOW:
      elevation_deg: 5.0
      margin_db: 38.00419553302864
    HIGH:
      elevation_deg: 5.0
      margin_db: 27.473295663109205
worst:
  station: Troll
  tier: HIGH
  margin_db: 25.973295663109205
  elevation_deg: 5.0
occupied_bandwidth:
  SAFE:
    symbol_rate: 2303.523035230352
    occupied_bw_khz: 3.1097560975609753
  LOW:
    symbol_rate: 36856.36856368563
    occupied_bw_khz: 49.756097560975604
  HIGH:
    symbol_rate: 73712.73712737126
    occupied_bw_khz: 99.51219512195121
```

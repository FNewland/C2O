# EOSAT-1 S-band telecommand uplink (books/S8 NUMBERS N3, Ch. 3 WE 3.6)

| Elevation (deg) | Station | Slant range (km) | TC 4 kbit/s (dB) |
|---|---|---|---|
| 5 | ground station | 2110.8 | 39.71 |
| 90 | ground station | 513.0 | 54.37 |

| Design-control table: ground station, TC, 5 deg | Value | Unit |
|---|---|---|
| EIRP | +53.00 | dBW |
| Slant range | 2110.8 | km |
| Free-space path loss | -165.07 | dB |
| Atmospheric loss | -2.87 | dB |
| Polarisation loss | -0.30 | dB |
| Pointing loss | -0.00 | dB |
| Implementation loss | -2.00 | dB |
| Receive G/T | -26.03 | dB/K |
| Boltzmann's constant (-k) | +228.60 | dBW/(K Hz) |
| C/N0 | +85.33 | dB-Hz |
| Data rate | -36.02 | dB-Hz |
| Eb/N0 | +49.31 | dB |
| Required Eb/N0 (after coding gain) | -9.60 | dB |
| Margin | +39.71 | dB |
| Received power at the antenna port | -82.23 | dBm |

## Methods used

- `geometry`: benchmarked (see VALIDATION.md)
- `fspl`: benchmarked (see VALIDATION.md)
- `budget`: benchmarked (see VALIDATION.md)
- `atm_cosec`: benchmarked (see VALIDATION.md)

## Checks

- **pass** every station, rung and elevation keeps at least 6 dB: worst 39.71 dB (ground station, TC, 5.00 deg)

## Result

```yaml
link:
  name: S-band uplink
  direction: uplink
  freq_mhz: 2025.0
  tx_power_dbw: 53.0
  tx_gain_dbi: 0.0
  eirp_dbw: 53.0
  alt_km: 513.0
  earth_radius_km: 6371.0
  k_dbw: -228.59916717321767
  atmosphere: cosec
sources:
  alt_m: orbit.yaml:altitude_km (blob 3c54c94fef)
  r_earth_m: orbit.yaml:earth_radius_km (blob 3c54c94fef)
  subsystems/ttc.yaml:sc_gain_dbi: subsystems/ttc.yaml:sc_gain_dbi (blob 79958acc3e)
  subsystems/ttc.yaml:ul_freq_mhz: subsystems/ttc.yaml:ul_freq_mhz (blob 79958acc3e)
  subsystems/ttc.yaml:atmospheric_loss_db: subsystems/ttc.yaml:atmospheric_loss_db
    (blob 79958acc3e)
  subsystems/ttc.yaml:polarization_loss_db: subsystems/ttc.yaml:polarization_loss_db
    (blob 79958acc3e)
  subsystems/ttc.yaml:implementation_loss_db: subsystems/ttc.yaml:implementation_loss_db
    (blob 79958acc3e)
  subsystems/ttc.yaml:required_eb_n0_db: subsystems/ttc.yaml:required_eb_n0_db (blob
    79958acc3e)
  subsystems/ttc.yaml:tc_uplink_rate_bps: subsystems/ttc.yaml:tc_uplink_rate_bps (blob
    79958acc3e)
margins:
  '5.0':
    ground station:
      TC:
        margin_db: 39.71384864181922
        cn0_dbhz: 85.33444855509885
        ebn0_db: 49.31384864181922
        range_km: 2110.840086596313
        fspl_db: 165.0653904367819
        atm_db: 2.8684283114174636
  '90.0':
    ground station:
      TC:
        margin_db: 54.36903631488516
        cn0_dbhz: 99.98963622816478
        ebn0_db: 63.96903631488516
        range_km: 513.0
        fspl_db: 152.77863107513343
        atm_db: 0.5
design_table:
  station: ground station
  tier: TC
  elevation_deg: 5.0
  range_km: 2110.840086596313
  eirp_dbw: 53.0
  fspl_db: 165.0653904367819
  atm_db: 2.8684283114174636
  pol_db: 0.3
  pointing_db: 0.0
  impl_db: 2.0
  other_db: 0.0
  gt_dbk: -26.030899869919438
  k_dbw: -228.59916717321767
  cn0_dbhz: 85.33444855509885
  rate_dbhz: 36.020599913279625
  ebn0_db: 49.31384864181922
  required_ebn0_db: 9.6
  margin_db: 39.71384864181922
  margin_cn0_route_db: 39.71384864181922
  received_isotropic_dbw: -115.23381874819937
  received_power_dbm: -82.23381874819937
  received_power_with_impl_dbm: -84.23381874819937
minimum_over_elevation:
  ground station:
    TC:
      elevation_deg: 5.0
      margin_db: 39.71384864181922
worst:
  station: ground station
  tier: TC
  margin_db: 39.71384864181922
  elevation_deg: 5.0
```

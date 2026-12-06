# EOSAT-1 study in SpaceCDF: exports and comparison with the simulator baseline

The study was entered headless (tools/missions/_build/spacecdf_eosat1.py): the 6u_eo_cubesat template's mission requirements, a mission need with four objectives, a product tree of knowledge-base parts, three ground stations and the read-only EOSAT-1 TM/TC database import. Files beside this one: `rollup.json`, `rtm.csv`, `requirements.json`, `readiness.json`, and the exported simulator files `sim_config_*.yaml`.

## Checks

- **pass** Dry mass with margins within the CDS 6U limit: 6.219 kg against 12.00 kg (cds:6U)
- **fail** Dry mass agrees with the simulator baseline within 10 %: SpaceCDF current best estimate 4.648 kg from knowledge-base parts; sim/configs/eosat1 prop.yaml sc_dry_mass_kg 12.00 kg
- **fail** Propellant load agrees with the simulator baseline: export 0.1 kg; baseline 0.378 kg iodine
- **pass** Battery capacity agrees with the simulator baseline: 100.0 Wh in both
- **fail** Exported simulator configuration passes the simulator's loaders: subsystems/prop.yaml: 2 validation errors for PropConfig
- **pass** Requirements derived from the objectives: 11 requirements suggested and accepted; 11 rows in rtm.csv
- **fail** Disposal requirement agrees with objective OBJ-4 (5 years): REQ-STD-011 states 25 years; OBJ-4 and REQ-MIS-004 state 5 years
- **fail** Orbit-average power available from the roll-up: sum of on-powers 75.4 W; orbit average None (needs the operating modes and duty cycles)

## Mass roll-up (kg)

| Unit | Quantity | CBE | Category | With margin |
|---|---|---|---|---|
| Iodine ion thruster | 1 | 1.2 | A | 1.26 |
| Imager | 1 | 1.1 | C | 1.21 |
| Structure 6U | 1 | 0.7 | A | 0.735 |
| Battery | 1 | 0.564 | A | 0.5922 |
| Reaction wheel | 4 | 0.46 | B | 0.483 |
| S-band transceiver | 1 | 0.246 | B | 0.2583 |
| EPS PCDU | 1 | 0.181 | A | 0.19 |
| Star tracker | 2 | 0.068 | A | 0.0714 |
| S-band patch | 1 | 0.045 | A | 0.0473 |
| Magnetorquer | 1 | 0.03 | A | 0.0315 |
| OBC | 1 | 0.024 | A | 0.0252 |
| GNSS receiver | 1 | 0.02 | A | 0.021 |
| Battery heater | 1 | 0.01 | B | 0.0105 |

Harness estimate 0.247 kg; system margin 20.0 %; total dry 6.219 kg; limit 12.0 kg.

## Simulator configuration export, by area

| Area | From the design | Default | Missing | Unsupported |
|---|---|---|---|---|
| mission | 4 | 2 | 0 | 0 |
| eps | 12 | 21 | 0 | 0 |
| aocs | 25 | 3 | 0 | 0 |
| tcs | 10 | 7 | 0 | 0 |
| obdh | 0 | 6 | 0 | 1 |
| ttc | 15 | 5 | 0 | 0 |
| payload | 8 | 5 | 0 | 0 |
| prop | 4 | 1 | 0 | 0 |
| geometry | 0 | 0 | 1 | 0 |
| tmtc | 9 | 2 | 0 | 0 |
| fdir | 12 | 1 | 0 | 0 |
| ops | 3 | 1 | 1 | 0 |

## Requirements

- `REQ-MIS-001` The system shall image coastal waters in four bands (443, 560, 665, 865 nm) (Ground sample distance <= 10 m at nadir, SNR >= 100 at 443 nm)
- `REQ-MIS-002` The system shall deliver the images of a day to the ground within 24 h (>= 2 GB per day downlinked)
- `REQ-MIS-003` The system shall operate for 3 years (Design life 3 years with end-of-life power balance positive)
- `REQ-MIS-004` The system shall leave orbit within 5 years of the end of the mission (Residual lifetime <= 5 years after disposal)
- `REQ-SYS-005` The system shall have a design lifetime of at least 3.0 years
- `REQ-SYS-006` The total spacecraft launch mass shall not exceed 16.0 kg
- `REQ-SYS-007` The total mission cost shall not exceed 10.0 MEUR
- `REQ-STD-008` The communication link shall close with at least 3 dB margin at minimum elevation
- `REQ-STD-009` The EPS shall provide positive power margin in all operating modes including eclipse
- `REQ-STD-010` The system shall comply with space debris mitigation requirements per applicable regulations
- `REQ-STD-011` The system shall be capable of disposal within 25 years of end-of-mission per space debris mitigation guidelines

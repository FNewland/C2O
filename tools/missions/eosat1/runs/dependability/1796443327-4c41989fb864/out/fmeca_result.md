# EOSAT-1 FMECA (books/D4 Chapter 5, Appendix B Table B.1)

| ID | Item | Failure mode | Severity | P (period) | PN | SN | CN | Critical | SPF | Detection | Compensating provision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| EPS-01 | Battery (8S1P) | One cell shorted | 3 (major) | 6.292e-03 | 3 | 2 | 6 | yes | no | FDIR eps.bus_voltage 27.7; S12 0x0105 | Protection board; ground re-baselines thresholds (S3 owns the finding) |
| EPS-02 | Battery (8S1P) | Cell open circuit | 2 (critical) | 4.199e-03 | 3 | 3 | 9 | yes | yes | ground: 0x0109 battery current zero; bus collapse | None (single string) |
| EPS-03 | Battery (8S1P) | Capacity fade beyond prediction | 3 (major) | 8.380e-03 | 3 | 2 | 6 | yes | no | FDIR eps.bat_soc 20; S12 0x0101 | Load-shed ladder; operations re-plan (O1) |
| EPS-04 | Battery (8S1P) | Overtemperature leading to thermal runaway | 1 (catastrophic) | 2.102e-03 | 3 | 4 | 12 | yes | no | FDIR tcs.temp_battery 42; FDIR tcs.temp_battery 50; S19 3002; cascade tcs_battery_overtemp | Heater thermostat; FDIR heater off; charge protection |
| TCS-01 | Battery heater | Thermostat fails closed (heater stuck on) | 2 (critical) | 1.314e-03 | 3 | 3 | 9 | yes | no | FDIR tcs.temp_battery 42 | FDIR forces heater line off; returns it to thermostat on clear |
| TCS-02 | Battery heater | Heater open circuit | 3 (major) | 1.314e-03 | 3 | 2 | 6 | yes | no | S12 0x0102 | Ground: attitude/thermal re-plan (FDIR <1 C rule cannot help) |
| EPS-05 | EPS control/MPPT | No charge regulation output | 2 (critical) | 9.813e-03 | 3 | 3 | 9 | yes | yes | FDIR eps.bat_soc 15; FDIR eps.bus_voltage 27.7 | None (single string) |
| EPS-06 | PDM path A | Distribution path open | 4 (minor or negligible) | 9.813e-03 | 3 | 1 | 3 | no | no | cascade eps_undervoltage; S12 0x0105 | PDM B, cold, by ground command |
| EPS-07 | Non-switchable lines (obc, ttc_rx) | Short to return | 1 (catastrophic) | 1.970e-03 | 3 | 4 | 12 | yes | no | - | Not defined in configs (D4-DR-52) |
| EPS-08 | Solar wing (one of two) | Fails to deploy | 3 (major) | 1.000e-02 | 3 | 2 | 6 | yes | no | ground: 0x0113 wing deployed flag; 0x014C/0x014D string yield; S12 0x014C | 1-of-2 wings; payload duty reduced |
| TTC-01 | S-band transponder (selected) | Receiver chain deaf (no TC accepted) | 4 (minor or negligible) | 3.106e-02 | 3 | 1 | 3 | no | no | ttc.yaml cmd_loss_switch_timeout_s; S19 4003 | Command-loss timer toggles to the other unit every 24 h |
| TTC-02 | S-band transponder (selected) | Transmitter or PA dead (TC still accepted) | 4 (minor or negligible) | 2.082e-02 | 3 | 1 | 3 | no | no | ground: no carrier; 0x050F PA temperature | Ground sends TTC_SWITCH_REDUNDANT (command path intact) |
| TTC-03 | S-band PA | Overtemperature | 4 (minor or negligible) | 5.000e-02 | 3 | 1 | 3 | no | no | FDIR ttc.pa_temp 75; S19 4002; S12 0x050F | PA off at 60 C (ea 4002), backstop at 75 C |
| TTC-04 | S-band patches (burn-wire release) | Release fails | 2 (critical) | 2.000e-02 | 3 | 3 | 9 | yes | yes | ground: 0x0520 antenna_deployed microswitch; RSSI step | Redundant burn-wire circuit (same mechanism) |
| OBDH-01 | OBC A | Hard failure (no boot) | 4 (minor or negligible) | 2.724e-02 | 3 | 1 | 3 | no | no | FDIR obdh.reboot_count 4; S12 0x030A | OBC B cold; switchover by ground command (D4-DR-51) |
| OBDH-02 | OBC A | Software hang or SEFI | 4 (minor or negligible) | 5.000e-01 | 4 | 1 | 4 | no | no | ground: hardware watchdog; 0x030A reboot_count; S19 5001 | Watchdog, auto-boot |
| OBDH-03 | CAN bus (active of A/B) | Bus failure | 4 (minor or negligible) | 1.314e-03 | 3 | 1 | 3 | no | no | FDIR obdh.can_bus_status 1; S19 5002 | Bus B via OBC_SELECT_BUS |
| AOCS-01 | Magnetometer (single string) | No output | 2 (critical) | 2.596e-02 | 3 | 3 | 9 | yes | yes | ground: 0x025C mag_enabled, 0x0277 field magnitude (ground only) | None (single string) |
| AOCS-02 | Magnetometer boom | Fails to deploy | 3 (major) | 2.000e-02 | 3 | 2 | 6 | yes | no | ground: field magnitude against IGRF (ground only) | Ground calibration of residual dipole |
| AOCS-03 | Reaction wheel (one of four) | Bearing seizure | 4 (minor or negligible) | 1.953e-02 | 3 | 1 | 3 | no | no | FDIR aocs.rw1_temp 65; S12 0x0207 | 3-of-4 pyramid |
| AOCS-04 | Gyro unit (3 FOG axes) | Rate output lost or biased | 2 (critical) | 2.596e-02 | 3 | 3 | 9 | yes | yes | S12 0x0270 | None (single unit) |
| AOCS-05 | Star camera ST1 | Blind or failed | 4 (minor or negligible) | 3.868e-02 | 3 | 1 | 3 | no | no | S12 0x0240; S19 2002 | ST2 (hot) |
| AOCS-06 | CSS head (one of six) | Open circuit | 4 (minor or negligible) | 1.314e-03 | 3 | 1 | 3 | no | no | ground: 0x027A-0x027F head currents (ground) | Six-head geometry |
| PLD-01 | Imager detector chain | No valid image data | 2 (critical) | 1.306e-02 | 3 | 3 | 9 | yes | yes | S12 0x0609 | None (single string) |
| PLD-02 | FPA cooler | Cooler fails on, FPA overheats | 3 (major) | 5.246e-03 | 3 | 2 | 6 | yes | no | S12 0x0408; S19 3001 | Payload line off (ea 3001) |
| PROP-01 | Iodine reservoir (seal, flow restrictor) | Iodine loss outside firing | 3 (major) | 1.306e-02 | 3 | 2 | 6 | yes | no | S12 0x0B04; S19 8004 | Reservoir heater off after each arc; inhibit on iodine loss (ea 8004) |
| PROP-02 | Iodine reservoir heater | Heater stuck on, reservoir above the iodine melting point (113.7 C) | 1 (catastrophic) | 1.000e-06 | 1 | 4 | 4 | yes | no | S12 0x0B04 | Design for minimum risk; heater off on reservoir hot (ea 8003); prop line off |

| ID | Item | Failure mode | Severity | CN | SPF |
|---|---|---|---|---|---|
| EPS-01 | Battery (8S1P) | One cell shorted | 3 | 6 | no |
| EPS-02 | Battery (8S1P) | Cell open circuit | 2 | 9 | yes |
| EPS-03 | Battery (8S1P) | Capacity fade beyond prediction | 3 | 6 | no |
| EPS-04 | Battery (8S1P) | Overtemperature leading to thermal runaway | 1 | 12 | no |
| TCS-01 | Battery heater | Thermostat fails closed (heater stuck on) | 2 | 9 | no |
| TCS-02 | Battery heater | Heater open circuit | 3 | 6 | no |
| EPS-05 | EPS control/MPPT | No charge regulation output | 2 | 9 | yes |
| EPS-07 | Non-switchable lines (obc, ttc_rx) | Short to return | 1 | 12 | no |
| EPS-08 | Solar wing (one of two) | Fails to deploy | 3 | 6 | no |
| TTC-04 | S-band patches (burn-wire release) | Release fails | 2 | 9 | yes |
| AOCS-01 | Magnetometer (single string) | No output | 2 | 9 | yes |
| AOCS-02 | Magnetometer boom | Fails to deploy | 3 | 6 | no |
| AOCS-04 | Gyro unit (3 FOG axes) | Rate output lost or biased | 2 | 9 | yes |
| PLD-01 | Imager detector chain | No valid image data | 2 | 9 | yes |
| PLD-02 | FPA cooler | Cooler fails on, FPA overheats | 3 | 6 | no |
| PROP-01 | Iodine reservoir (seal, flow restrictor) | Iodine loss outside firing | 3 | 6 | no |
| PROP-02 | Iodine reservoir heater | Heater stuck on, reservoir above the iodine melting point (113.7 C) | 1 | 4 | no |

| Process step | SN | PN | DN | CN | Critical |
|---|---|---|---|---|---|
| Wrong die or tool setting (under-crimp) | 3 | 2 | 3 | 18 | yes |
| Strands cut during stripping | 2 | 3 | 3 | 18 | yes |
| Insulation trapped in barrel | 3 | 2 | 2 | 12 | yes |
| Contact not seated in connector | 3 | 2 | 1 | 6 | yes |
| Wrong contact part number | 2 | 1 | 1 | 2 | no |
| Bellmouth missing | 1 | 2 | 2 | 4 | no |

## Methods used

- `fmeca_scoring`: benchmarked (see VALIDATION.md)

## Notes

- RPN comparison: Spearman rank correlation between CN and RPN = 0.90. The RPN is shown for comparison only; ECSS-Q-ST-30-02C ranks by CN.
- 8 of 17 FDIR rules are not cited by any row (listed in the result).
- Severity 1-2 rows with no on-board detection: EPS-02, EPS-07, TTC-04, AOCS-01.

## Checks

- **pass** every on-board detection reference exists in the EOSAT-1 configuration: all 44 detection references resolved

## Result

```yaml
numbers:
  P:EPS-01: 0.006291644195142165
  CN:EPS-01: 6
  P:EPS-02: 0.004198840117320857
  CN:EPS-02: 9
  P:EPS-03: 0.00838004997631081
  CN:EPS-03: 6
  P:EPS-04: 0.0021016284797940044
  CN:EPS-04: 12
  P:TCS-01: 0.0013140358977724587
  CN:TCS-01: 9
  P:TCS-02: 0.0013140358977724587
  CN:TCS-02: 6
  P:EPS-05: 0.009813282399437906
  CN:EPS-05: 9
  P:EPS-06: 0.009813282399437906
  CN:EPS-06: 3
  P:EPS-07: 0.0019704061959027186
  CN:EPS-07: 12
  P:EPS-08: 0.010000000000000009
  CN:EPS-08: 6
  P:TTC-01: 0.03106485581794316
  CN:TTC-01: 3
  P:TTC-02: 0.020818636716830596
  CN:TTC-02: 3
  P:TTC-03: 0.05
  CN:TTC-03: 3
  P:TTC-04: 0.020000000000000018
  CN:TTC-04: 9
  P:OBDH-01: 0.027235148798109843
  CN:OBDH-01: 3
  P:OBDH-02: 0.5
  CN:OBDH-02: 4
  P:OBDH-03: 0.0013140358977724587
  CN:OBDH-03: 3
  P:AOCS-01: 0.025955218989824558
  CN:AOCS-01: 9
  P:AOCS-02: 0.020000000000000018
  CN:AOCS-02: 6
  P:AOCS-03: 0.01953026428742477
  CN:AOCS-03: 3
  P:AOCS-04: 0.025955218989824558
  CN:AOCS-04: 9
  P:AOCS-05: 0.03867909735171282
  CN:AOCS-05: 3
  P:AOCS-06: 0.0013140358977724587
  CN:AOCS-06: 3
  P:PLD-01: 0.01306292955924715
  CN:PLD-01: 9
  P:PLD-02: 0.005245792521797132
  CN:PLD-02: 6
  P:PROP-01: 0.01306292955924715
  CN:PROP-01: 6
  P:PROP-02: 1.0e-06
  CN:PROP-02: 4
  n_rows: 27
  n_critical: 17
  critical:
  - EPS-01
  - EPS-02
  - EPS-03
  - EPS-04
  - TCS-01
  - TCS-02
  - EPS-05
  - EPS-07
  - EPS-08
  - TTC-04
  - AOCS-01
  - AOCS-02
  - AOCS-04
  - PLD-01
  - PLD-02
  - PROP-01
  - PROP-02
  n_spf: 6
  spf:
  - EPS-02
  - EPS-05
  - TTC-04
  - AOCS-01
  - AOCS-04
  - PLD-01
  n_catastrophic: 3
  pn_counts:
    '1': 1
    '2': 0
    '3': 25
    '4': 1
  sev12_without_onboard_detection:
  - EPS-02
  - EPS-07
  - TTC-04
  - AOCS-01
  n_PN1: 1
  n_PN2: 0
  n_PN3: 25
  n_PN4: 1
  critical[tailored]:
  - EPS-01
  - EPS-02
  - EPS-03
  - EPS-04
  - TCS-01
  - EPS-05
  - EPS-07
  - EPS-08
  - TTC-04
  - AOCS-01
  - AOCS-02
  - AOCS-04
  - PLD-01
  - PLD-02
  - PROP-01
  - PROP-02
  n_critical[tailored]: 16
  spearman_CN_RPN: 0.8994879825960899
  rpn_top5:
  - EPS-07
  - EPS-02
  - TTC-04
  - AOCS-01
  - AOCS-02
  critical_not_rpn:
  - AOCS-02
  - AOCS-04
  - EPS-01
  - EPS-03
  - EPS-04
  - EPS-05
  - EPS-08
  - PLD-01
  - PLD-02
  - PROP-01
  - PROP-02
  - TCS-01
  - TCS-02
  rpn_not_critical: []
  RPN:EPS-01: 9
  RPN:EPS-02: 36
  RPN:EPS-03: 9
  RPN:EPS-04: 15
  RPN:TCS-01: 12
  RPN:TCS-02: 9
  RPN:EPS-05: 12
  RPN:EPS-06: 3
  RPN:EPS-07: 75
  RPN:EPS-08: 9
  RPN:TTC-01: 3
  RPN:TTC-02: 9
  RPN:TTC-03: 3
  RPN:TTC-04: 36
  RPN:OBDH-01: 3
  RPN:OBDH-02: 5
  RPN:OBDH-03: 3
  RPN:AOCS-01: 36
  RPN:AOCS-02: 27
  RPN:AOCS-03: 3
  RPN:AOCS-04: 12
  RPN:AOCS-05: 3
  RPN:AOCS-06: 9
  RPN:PLD-01: 12
  RPN:PLD-02: 9
  RPN:PROP-01: 9
  RPN:PROP-02: 5
  missing_refs: []
  n_fdir_rules: 17
  fdir_rules_not_cited:
  - aocs.att_error 5
  - aocs.rw2_temp 65
  - aocs.rw3_temp 65
  - aocs.rw4_temp 65
  - aocs.wheels_enabled 2
  - eps.bus_voltage 26.1
  - obdh.temp 65
  - tcs.temp_battery 1
  n_fdir_rules_not_cited: 8
  process_CN:
  - 18
  - 18
  - 12
  - 6
  - 2
  - 4
  process_critical:
  - Wrong die or tool setting (under-crimp)
  - Strands cut during stripping
  - Insulation trapped in barrel
  - Contact not seated in connector
config_sources:
  fdir: subsystems/fdir.yaml (blob 91f605d6a1)
  s12: monitoring/s12_definitions.yaml (blob dde54751a3)
  s19: monitoring/s19_rules.yaml (blob 4b339b319e)
  prop: fdir/fault_propagation.yaml (blob ae3f5500f7)
  ttc: subsystems/ttc.yaml (blob 79958acc3e)
scheme:
  document: ECSS-Q-ST-30-02C, ECSS Secretariat, ESA-ESTEC, 6 March 2009
  severity: Table 5-1
  probability: Table 5-2 (example levels), clause 5.2g (tailoring)
  criticality: clauses 5.2n and 5.3a
```

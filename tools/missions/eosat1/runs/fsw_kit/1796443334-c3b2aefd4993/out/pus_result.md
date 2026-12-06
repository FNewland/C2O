# EOSAT-1 PUS-C service and subservice coverage (S7 Appendix A Table A.1, Ch. 1 counts)

| service | label | TCs | TC subtypes | TM subtypes (lower bound) | standard TC types used | capacity |
|---|---|---|---|---|---|---|
| 1 | Request Verification | 0 | - | - | 0/0 | - |
| 2 | Device Access | 49 | 1, 8 | 9 | 2/8 | - |
| 3 | Housekeeping | 4 | 5, 6, 27, 31 | 25 | 4/25 | default_interval_s 4; max_sids 32 |
| 5 | Event Reporting | 2 | 5, 6 | 1, 2, 3, 4 | 2/3 | max_log_entries 500 |
| 6 | Memory Management | 8 | 2, 5, 9 | - | 3/17 | max_dump_bytes 4096 |
| 8 | Function Management | 120 | 1 | 2!, 130* | 1/1 | - |
| 9 | Time Management | 2 | 128*, 129* | 2 | 0/1 | - |
| 11 | Time-Tagged Scheduling | 6 | 1, 2, 3, 4, 5, 16 | 10 | 6/23 | max_commands 256 |
| 12 | Onboard Monitoring | 7 | 1, 2, 5, 6, 8, 15, 16 | 9 | 7/22 | max_definitions 64 |
| 13 | Large Data Transfer | 4 | 128*, 130*, 132*, 133* | 129*, 131* | 0/3 | - |
| 15 | Onboard Storage | 5 | 1, 2, 11, 12, 128* | 13 | 4/30 | store 1 HK Store: 18000, store 2 Event Store: 2000, store 3 Science Store: 10000, store 4 Alarm Store: 500 |
| 17 | Connection Test | 1 | 1 | - | 1/2 | - |
| 18 | On-Board Control Procedures | 5 | 1, 2, 3, 4, 8 | 9 | 5/18 | max_procedures 16; max_steps_per_procedure 32 |
| 19 | Event-Action | 5 | 1, 2, 4, 5, 10 | 11 | 5/9 | max_rules 32 |
| 20 | Parameter Management | 2 | 1, 3 | - | 2/5 | - |

* mission-specific subtype (>= 128); ! subtype below 128 that the standard does not define

| service | subservice | TC types used/defined | TM types used/defined | TC subtypes used |
|---|---|---|---|---|
| 2 | device access | 2/8 | 1/3 | 1, 8 |
| 3 | housekeeping reporting | 4/9 | 1/3 | 5, 6, 27, 31 |
| 3 | diagnostic reporting | 0/9 | 0/3 | - |
| 3 | parameter functional reporting configuration | 0/7 | 0/1 | - |
| 5 | event reporting | 2/3 | 4/5 | 5, 6 |
| 6 | raw data memory management | 3/6 | 0/2 | 2, 5, 9 |
| 6 | structured data memory management | 0/6 | 0/3 | - |
| 6 | common memory management | 0/1 | 0/0 | - |
| 6 | memory configuration | 0/4 | 0/0 | - |
| 8 | function management | 1/1 | 0/0 | 1 |
| 9 | time reporting | 0/0 | 1/2 | - |
| 9 | time reporting control | 0/1 | 0/0 | - |
| 11 | time-based scheduling | 6/23 | 1/4 | 1, 2, 3, 4, 5, 16 |
| 12 | parameter monitoring | 7/12 | 1/4 | 1, 2, 5, 6, 8, 15, 16 |
| 12 | functional monitoring | 0/10 | 0/2 | - |
| 13 | large packet downlink | 0/0 | 0/3 | - |
| 13 | large packet uplink | 0/3 | 0/1 | - |
| 15 | storage and retrieval | 4/18 | 1/3 | 1, 2, 11, 12 |
| 15 | packet selection | 0/12 | 0/4 | - |
| 17 | test | 1/2 | 0/2 | 1 |
| 18 | OBCP management | 5/16 | 1/2 | 1, 2, 3, 4, 8 |
| 18 | OBCP engine management | 0/2 | 0/0 | - |
| 19 | event-action | 5/9 | 1/2 | 1, 2, 4, 5, 10 |
| 20 | parameter management | 2/5 | 0/2 | 1, 3 |

## Findings

- service 1 (Request Verification) is configured and has no telecommand in the catalogue
- TM[8,2] is below 128 and not defined by ecss-e-st-70-41c (named in tc_catalog.yaml PROP_GET_STATUS)

## Result

```yaml
standard: ECSS-E-ST-70-41C, Space engineering - Telemetry and telecommand packet utilization, 15 April 2016
totals:
  telecommands: 220
  tc_services: 14
  configured_services: 15
  configured_without_tc:
  - 1
  tc_services_not_configured: []
  s8_functions: 120
  s8_function_space: 256
  s2_on_off_devices: 48
  criticality:
    caution: 15
    critical: 5
    normal: 1
    unmarked: 199
  tc_per_service:
    '2': 49
    '3': 4
    '5': 2
    '6': 8
    '8': 120
    '9': 2
    '11': 6
    '12': 7
    '13': 4
    '15': 5
    '17': 1
    '18': 5
    '19': 5
    '20': 2
  standard_tc_types_used: 42
  standard_tc_types_in_used_services: 167
  mission_tc_types: 7
  nonstandard_types: 1
  standard_message_types: 318
services:
- service: 1
  label: Request Verification
  standard_name: request verification
  configured: true
  capacities: {}
  n_tc: 0
  tc_subtypes: {}
  tm_subtypes: []
  tc_classes: {}
  tm_classes: {}
  std_tc: 0
  std_tm: 9
  std_tc_used: 0
  std_tm_used: 0
- service: 2
  label: Device Access
  standard_name: device access
  configured: true
  capacities: {}
  n_tc: 49
  tc_subtypes:
    '1': 48
    '8': 1
  tm_subtypes:
  - 9
  tc_classes:
    '1': standard
    '8': standard
  tm_classes:
    '9': standard
  std_tc: 8
  std_tm: 3
  std_tc_used: 2
  std_tm_used: 1
- service: 3
  label: Housekeeping
  standard_name: housekeeping
  configured: true
  capacities:
    default_interval_s: 4
    max_sids: 32
  n_tc: 4
  tc_subtypes:
    '5': 1
    '6': 1
    '27': 1
    '31': 1
  tm_subtypes:
  - 25
  tc_classes:
    '5': standard
    '6': standard
    '27': standard
    '31': standard
  tm_classes:
    '25': standard
  std_tc: 25
  std_tm: 7
  std_tc_used: 4
  std_tm_used: 1
- service: 5
  label: Event Reporting
  standard_name: event reporting
  configured: true
  capacities:
    max_log_entries: 500
  n_tc: 2
  tc_subtypes:
    '5': 1
    '6': 1
  tm_subtypes:
  - 1
  - 2
  - 3
  - 4
  tc_classes:
    '5': standard
    '6': standard
  tm_classes:
    '1': standard
    '2': standard
    '3': standard
    '4': standard
  std_tc: 3
  std_tm: 5
  std_tc_used: 2
  std_tm_used: 4
- service: 6
  label: Memory Management
  standard_name: memory management
  configured: true
  capacities:
    max_dump_bytes: 4096
  n_tc: 8
  tc_subtypes:
    '2': 5
    '5': 2
    '9': 1
  tm_subtypes: []
  tc_classes:
    '2': standard
    '5': standard
    '9': standard
  tm_classes: {}
  std_tc: 17
  std_tm: 5
  std_tc_used: 3
  std_tm_used: 0
- service: 8
  label: Function Management
  standard_name: function management
  configured: true
  capacities: {}
  n_tc: 120
  tc_subtypes:
    '1': 120
  tm_subtypes:
  - 2
  - 130
  tc_classes:
    '1': standard
  tm_classes:
    '2': nonstandard
    '130': mission
  std_tc: 1
  std_tm: 0
  std_tc_used: 1
  std_tm_used: 0
- service: 9
  label: Time Management
  standard_name: time management
  configured: true
  capacities: {}
  n_tc: 2
  tc_subtypes:
    '128': 1
    '129': 1
  tm_subtypes:
  - 2
  tc_classes:
    '128': mission
    '129': mission
  tm_classes:
    '2': standard
  std_tc: 1
  std_tm: 2
  std_tc_used: 0
  std_tm_used: 1
- service: 11
  label: Time-Tagged Scheduling
  standard_name: time-based scheduling
  configured: true
  capacities:
    max_commands: 256
  n_tc: 6
  tc_subtypes:
    '1': 1
    '2': 1
    '3': 1
    '4': 1
    '5': 1
    '16': 1
  tm_subtypes:
  - 10
  tc_classes:
    '1': standard
    '2': standard
    '3': standard
    '4': standard
    '5': standard
    '16': standard
  tm_classes:
    '10': standard
  std_tc: 23
  std_tm: 4
  std_tc_used: 6
  std_tm_used: 1
- service: 12
  label: Onboard Monitoring
  standard_name: on-board monitoring
  configured: true
  capacities:
    max_definitions: 64
  n_tc: 7
  tc_subtypes:
    '1': 1
    '2': 1
    '5': 1
    '6': 1
    '8': 1
    '15': 1
    '16': 1
  tm_subtypes:
  - 9
  tc_classes:
    '1': standard
    '2': standard
    '5': standard
    '6': standard
    '8': standard
    '15': standard
    '16': standard
  tm_classes:
    '9': standard
  std_tc: 22
  std_tm: 6
  std_tc_used: 7
  std_tm_used: 1
- service: 13
  label: Large Data Transfer
  standard_name: large packet transfer
  configured: true
  capacities: {}
  n_tc: 4
  tc_subtypes:
    '128': 1
    '130': 1
    '132': 1
    '133': 1
  tm_subtypes:
  - 129
  - 131
  tc_classes:
    '128': mission
    '130': mission
    '132': mission
    '133': mission
  tm_classes:
    '129': mission
    '131': mission
  std_tc: 3
  std_tm: 4
  std_tc_used: 0
  std_tm_used: 0
- service: 15
  label: Onboard Storage
  standard_name: on-board storage and retrieval
  configured: true
  capacities:
    stores:
    - id: 1
      name: HK Store
      capacity_packets: 18000
    - id: 2
      name: Event Store
      capacity_packets: 2000
    - id: 3
      name: Science Store
      capacity_packets: 10000
    - id: 4
      name: Alarm Store
      capacity_packets: 500
  n_tc: 5
  tc_subtypes:
    '1': 1
    '2': 1
    '11': 1
    '12': 1
    '128': 1
  tm_subtypes:
  - 13
  tc_classes:
    '1': standard
    '2': standard
    '11': standard
    '12': standard
    '128': mission
  tm_classes:
    '13': standard
  std_tc: 30
  std_tm: 7
  std_tc_used: 4
  std_tm_used: 1
- service: 17
  label: Connection Test
  standard_name: test
  configured: true
  capacities: {}
  n_tc: 1
  tc_subtypes:
    '1': 1
  tm_subtypes: []
  tc_classes:
    '1': standard
  tm_classes: {}
  std_tc: 2
  std_tm: 2
  std_tc_used: 1
  std_tm_used: 0
- service: 18
  label: On-Board Control Procedures
  standard_name: on-board control procedure
  configured: true
  capacities:
    max_procedures: 16
    max_steps_per_procedure: 32
  n_tc: 5
  tc_subtypes:
    '1': 1
    '2': 1
    '3': 1
    '4': 1
    '8': 1
  tm_subtypes:
  - 9
  tc_classes:
    '1': standard
    '2': standard
    '3': standard
    '4': standard
    '8': standard
  tm_classes:
    '9': standard
  std_tc: 18
  std_tm: 2
  std_tc_used: 5
  std_tm_used: 1
- service: 19
  label: Event-Action
  standard_name: event-action
  configured: true
  capacities:
    max_rules: 32
  n_tc: 5
  tc_subtypes:
    '1': 1
    '2': 1
    '4': 1
    '5': 1
    '10': 1
  tm_subtypes:
  - 11
  tc_classes:
    '1': standard
    '2': standard
    '4': standard
    '5': standard
    '10': standard
  tm_classes:
    '11': standard
  std_tc: 9
  std_tm: 2
  std_tc_used: 5
  std_tm_used: 1
- service: 20
  label: Parameter Management
  standard_name: parameter management
  configured: true
  capacities: {}
  n_tc: 2
  tc_subtypes:
    '1': 1
    '3': 1
  tm_subtypes: []
  tc_classes:
    '1': standard
    '3': standard
  tm_classes: {}
  std_tc: 5
  std_tm: 2
  std_tc_used: 2
  std_tm_used: 0
subservices:
- service: 1
  subservice: routing and reporting
  std_tc: []
  std_tm:
  - 10
  used_tc: []
  used_tm: []
  tc_fraction: null
- service: 1
  subservice: acceptance and reporting
  std_tc: []
  std_tm:
  - 1
  - 2
  used_tc: []
  used_tm: []
  tc_fraction: null
- service: 1
  subservice: execution reporting
  std_tc: []
  std_tm:
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
  used_tc: []
  used_tm: []
  tc_fraction: null
- service: 2
  subservice: device access
  std_tc:
  - 1
  - 2
  - 4
  - 5
  - 7
  - 8
  - 10
  - 11
  std_tm:
  - 6
  - 9
  - 12
  used_tc:
  - 1
  - 8
  used_tm:
  - 9
  tc_fraction: 0.25
- service: 3
  subservice: housekeeping reporting
  std_tc:
  - 1
  - 3
  - 5
  - 6
  - 9
  - 27
  - 29
  - 31
  - 33
  std_tm:
  - 10
  - 25
  - 35
  used_tc:
  - 5
  - 6
  - 27
  - 31
  used_tm:
  - 25
  tc_fraction: 0.4444444444444444
- service: 3
  subservice: diagnostic reporting
  std_tc:
  - 2
  - 4
  - 7
  - 8
  - 11
  - 28
  - 30
  - 32
  - 34
  std_tm:
  - 12
  - 26
  - 36
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 3
  subservice: parameter functional reporting configuration
  std_tc:
  - 37
  - 38
  - 39
  - 40
  - 42
  - 43
  - 44
  std_tm:
  - 41
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 5
  subservice: event reporting
  std_tc:
  - 5
  - 6
  - 7
  std_tm:
  - 1
  - 2
  - 3
  - 4
  - 8
  used_tc:
  - 5
  - 6
  used_tm:
  - 1
  - 2
  - 3
  - 4
  tc_fraction: 0.6666666666666666
- service: 6
  subservice: raw data memory management
  std_tc:
  - 2
  - 5
  - 9
  - 11
  - 19
  - 20
  std_tm:
  - 6
  - 10
  used_tc:
  - 2
  - 5
  - 9
  used_tm: []
  tc_fraction: 0.5
- service: 6
  subservice: structured data memory management
  std_tc:
  - 1
  - 3
  - 7
  - 17
  - 21
  - 22
  std_tm:
  - 4
  - 8
  - 18
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 6
  subservice: common memory management
  std_tc:
  - 12
  std_tm: []
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 6
  subservice: memory configuration
  std_tc:
  - 13
  - 14
  - 15
  - 16
  std_tm: []
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 8
  subservice: function management
  std_tc:
  - 1
  std_tm: []
  used_tc:
  - 1
  used_tm: []
  tc_fraction: 1.0
- service: 9
  subservice: time reporting
  std_tc: []
  std_tm:
  - 2
  - 3
  used_tc: []
  used_tm:
  - 2
  tc_fraction: null
- service: 9
  subservice: time reporting control
  std_tc:
  - 1
  std_tm: []
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 11
  subservice: time-based scheduling
  std_tc:
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
  - 9
  - 11
  - 12
  - 14
  - 15
  - 16
  - 17
  - 18
  - 20
  - 21
  - 22
  - 23
  - 24
  - 25
  - 26
  std_tm:
  - 10
  - 13
  - 19
  - 27
  used_tc:
  - 1
  - 2
  - 3
  - 4
  - 5
  - 16
  used_tm:
  - 10
  tc_fraction: 0.2608695652173913
- service: 12
  subservice: parameter monitoring
  std_tc:
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
  - 10
  - 13
  - 15
  - 16
  std_tm:
  - 9
  - 11
  - 12
  - 14
  used_tc:
  - 1
  - 2
  - 5
  - 6
  - 8
  - 15
  - 16
  used_tm:
  - 9
  tc_fraction: 0.5833333333333334
- service: 12
  subservice: functional monitoring
  std_tc:
  - 17
  - 18
  - 19
  - 20
  - 21
  - 22
  - 23
  - 24
  - 25
  - 27
  std_tm:
  - 26
  - 28
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 13
  subservice: large packet downlink
  std_tc: []
  std_tm:
  - 1
  - 2
  - 3
  used_tc: []
  used_tm: []
  tc_fraction: null
- service: 13
  subservice: large packet uplink
  std_tc:
  - 9
  - 10
  - 11
  std_tm:
  - 16
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 15
  subservice: storage and retrieval
  std_tc:
  - 1
  - 2
  - 9
  - 11
  - 12
  - 14
  - 15
  - 16
  - 17
  - 18
  - 20
  - 21
  - 22
  - 24
  - 25
  - 26
  - 27
  - 28
  std_tm:
  - 13
  - 19
  - 23
  used_tc:
  - 1
  - 2
  - 11
  - 12
  used_tm:
  - 13
  tc_fraction: 0.2222222222222222
- service: 15
  subservice: packet selection
  std_tc:
  - 3
  - 4
  - 5
  - 29
  - 30
  - 31
  - 32
  - 33
  - 34
  - 35
  - 37
  - 39
  std_tm:
  - 6
  - 36
  - 38
  - 40
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 17
  subservice: test
  std_tc:
  - 1
  - 3
  std_tm:
  - 2
  - 4
  used_tc:
  - 1
  used_tm: []
  tc_fraction: 0.5
- service: 18
  subservice: OBCP management
  std_tc:
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 7
  - 8
  - 12
  - 13
  - 14
  - 15
  - 16
  - 17
  - 19
  - 20
  std_tm:
  - 9
  - 18
  used_tc:
  - 1
  - 2
  - 3
  - 4
  - 8
  used_tm:
  - 9
  tc_fraction: 0.3125
- service: 18
  subservice: OBCP engine management
  std_tc:
  - 21
  - 22
  std_tm: []
  used_tc: []
  used_tm: []
  tc_fraction: 0.0
- service: 19
  subservice: event-action
  std_tc:
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 8
  - 9
  - 10
  std_tm:
  - 7
  - 11
  used_tc:
  - 1
  - 2
  - 4
  - 5
  - 10
  used_tm:
  - 11
  tc_fraction: 0.5555555555555556
- service: 20
  subservice: parameter management
  std_tc:
  - 1
  - 3
  - 4
  - 5
  - 6
  std_tm:
  - 2
  - 7
  used_tc:
  - 1
  - 3
  used_tm: []
  tc_fraction: 0.4
findings:
- id: no-tc
  text: service 1 (Request Verification) is configured and has no telecommand in the catalogue
- id: nonstandard-subtype
  text: TM[8,2] is below 128 and not defined by ecss-e-st-70-41c (named in tc_catalog.yaml PROP_GET_STATUS)
provenance:
  mcs/pus_services.yaml: d7f15bed967d10fff09aaaddfc5e2f6764d280d6
  commands/tc_catalog.yaml: d032a9ce77fc0685d7dfb9b6b1b6459f1636d3b9
  root: sim/configs/eosat1
```

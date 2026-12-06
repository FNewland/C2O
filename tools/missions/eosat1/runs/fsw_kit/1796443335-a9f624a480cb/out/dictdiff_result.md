# S7 WE6.3: EOSAT-1 database (YAML) against its generated XTCE

| section | A | B | matched | only A | only B | mismatches |
|---|---|---|---|---|---|---|
| commands | 220 | 220 | 220 | 0 | 0 | 0 |
| telemetry | 459 | 472 | 459 | 0 | 13 | 0 |

| HK SIDs (A) | containers (B) | SIDs without container |
|---|---|---|
| 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12 | 1, 2, 3, 4, 5, 6, 12 | 7, 8, 9, 11 |

## Checks

- **FAIL** dictionaries agree: see sections

## Result

```yaml
a: EOSAT-1
b: EOSAT-1
rule: xtce
sections:
  commands:
    section: commands
    n_a: 220
    n_b: 220
    matched: 220
    only_a: []
    only_b: []
    mismatches: []
  telemetry:
    section: telemetry
    n_a: 459
    n_b: 472
    matched: 459
    only_a: []
    only_b:
    - ccsds_Version
    - ccsds_PacketType
    - ccsds_SecHdrFlag
    - ccsds_APID
    - ccsds_SeqFlags
    - ccsds_SeqCount
    - ccsds_DataLength
    - pus_PUSMisc
    - pus_Service
    - pus_Subtype
    - pus_CUCCoarse
    - pus_CUCFine
    - hk_SID
    mismatches: []
hk:
  sids:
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
  containers:
  - 1
  - 2
  - 3
  - 4
  - 5
  - 6
  - 12
  without_container:
  - 7
  - 8
  - 9
  - 11
  container_without_sid: []
counts:
  a:
    commands: 220
    telemetry: 459
    events: 156
    parameters: 0
    hk_sids: 11
  b:
    commands: 220
    telemetry: 472
    events: 0
    parameters: 0
    hk_sids: 7
```

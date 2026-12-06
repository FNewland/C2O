# EOSAT-1 PUS dialect: published vectors, the two profiles, spacepackets cross-check

## vectors

| Vector | Profile | Octets | Hex | Result | Detail |
|---|---|---|---|---|---|
| TC[17,1] EOSAT-1 (S7 5-1) | eosat1 | 11 | 18 01 C0 01 00 04 20 11 01 7A 41 | pass | octets equal |
| TM[3,25] SID 11 beacon (S7 5-27) | eosat1 | 29 | 08 02 C0 01 00 16 10 03 19 32 9F 79 00 80 00 00 0B 0B 90 18 C4 00 00 02 00 00 01 3D 15 | pass | octets equal |
| TC[17,1] PUS-C (spacepackets example) | pus-c | 13 | 18 01 C0 00 00 06 2F 11 01 00 00 16 1D | pass | octets equal |
| TM[17,2] PUS-C, no time (spacepackets example) | pus-c-notime | 15 | 08 01 C0 00 00 08 20 11 02 00 00 00 00 86 D7 | pass | octets equal |
| TM[1,1] for TC seq 100 (EOSAT-1) | eosat1 | 21 | 08 01 C0 07 00 0E 10 01 01 31 F4 F7 00 00 00 00 00 40 64 FF 5A | pass | 21 octets |
| HK_REQUEST(sid=1) EOSAT-1 | eosat1 | 13 | 18 01 C0 02 00 06 20 03 1B 00 01 9E 0E | pass | 13 octets |
| EOSAT-1 TM read with the PUS-C profile shows PUS-01 | pus-c | 29 | 08 02 C0 01 00 16 10 03 19 32 9F 79 00 80 00 00 0B 0B 90 18 C4 00 00 02 00 00 01 3D 15 | pass | problems as expected: TM PUS version 1, profile pus-c expects 2 |
| Corrupted CRC is detected | eosat1 | 11 | 18 01 C3 F0 00 04 20 11 01 00 00 | pass | problems as expected: CRC mismatch |

## spacepackets 0.32.0

| Vector | PUS version read | CRC ok | Length | Agreement |
|---|---|---|---|---|
| TC[17,1] EOSAT-1 (S7 5-1) | PUS_C | True | 11 | agrees |
| TM[3,25] SID 11 beacon (S7 5-27) | PUS_A | True | 29 | agrees |
| TC[17,1] PUS-C (spacepackets example) | PUS_C | True | 13 | agrees |
| TM[17,2] PUS-C, no time (spacepackets example) | PUS_C | True | 15 | agrees |
| TM[1,1] for TC seq 100 (EOSAT-1) | PUS_A | True | 21 | agrees |
| HK_REQUEST(sid=1) EOSAT-1 | PUS_C | True | 13 | agrees |
| EOSAT-1 TM read with the PUS-C profile shows PUS-01 | PUS_A | True | 29 | agrees |
| Corrupted CRC is detected | unreadable: b'\x18\x01\xc3\xf0\x00\x04 \x11\x01\x00\x00' | False | 11 | agrees |

## findings

| ID | Item | EOSAT-1 | PUS-C | Effect | Evidence | Class |
|---|---|---|---|---|---|---|
| PUS-01 | TM secondary header, first octet | 0x10 on every TM packet: PUS version field 1 (the PUS-A layout: spare, version 1, spare); mission.yaml declares pus_version: 2 | TM packet PUS version number 2 (ECSS-E-ST-70-41C 7.4.3.1c), so 0x2s with s the time reference status | a PUS-C ground segment rejects or misreads every EOSAT-1 TM packet | wire | deviation |
| PUS-02 | TM secondary header, message type counter and destination ID | absent (9-octet secondary header: 3 + CUC 6) | message type counter and destination ID present (7.4.3.1h, i); TM[1,x] destination = TC source ID (8.1.1b) | 4 more octets per TM packet under PUS-C; verification reports cannot be routed to a source | wire | deviation |
| PUS-03 | TC secondary header, source ID | absent (3-octet secondary header) | source ID present (7.4.4.1f) | 2 more octets per TC under PUS-C | wire | deviation |
| PUS-04 | TC acknowledgement flags | sent as 0000 (no success reports requested); the simulator sends TM[1,1], [1,3] and [1,7] regardless | each flag requests one success report (7.4.4.1d) | the flags carry no meaning on EOSAT-1; the OBSW follows the simulator (always reports) | wire | deviation |
| PUS-05 | Request identifier in TM[1,x] | TM[1,1/2/7/8]: 32-bit (APID << 14 \| seq); TM[1,3/4/5]: 16-bit sequence count only | one request ID layout for every TM[1,x] (packet version, type, flag, APID, sequence flags and count) | two decoders needed; TM[1,3] cannot tell two APIDs apart | static | deviation |
| PUS-06 | TM[20,2] data field | parameter ID u16, validity u8, value float32 (7 octets) on the wire | sim/docs/PUS_SERVICE_REFERENCE.md S20 table says parameter ID + value (6 octets) | a ground decoder written from the reference reads a wrong value | wire | doc |
| PUS-07 | TC[5,5] / TC[5,6] effect | tc_catalog.yaml and the reference declare event_id uint16; the simulator's model stores the first octet as an event *type* in a set that nothing on the emission path reads: TM[1,7] is returned and the event is still reported | TC[5,5]/[5,6] enable or disable the generation of the named event definitions (ECSS-E-ST-70-41C ST[05]; clause to confirm) | event reporting cannot be disabled from the ground (PUS_SERVICE_REFERENCE §S1 relies on TC(5,6) to silence 0x030B) | probe P3 | defect |
| PUS-08 | TC packet error control at acceptance | the simulator's model executes a telecommand whose CRC does not match (TM[1,1], [1,3], [1,7]) | packet error control checked before acceptance, failure reported by TM[1,2] (ST[01] acceptance; clause to confirm) | a corrupted command can execute | probe P1 | defect |
| PUS-09 | TC[3,31] interval range | an interval of 5000 s is accepted (TM[1,7]); reference says valid range 1-3600 s | a request with an invalid argument fails verification (ST[01]; clause to confirm) | a typing error silences the HK structure for that long (SID 1 at 5000 s: 83 min without EPS HK) | probe P2 | defect |
| PUS-10 | TC[20,3] on a measured parameter | accepted (TM[1,7]); the model overwrites the value on its next tick | ST[20] sets on-board parameters (ECSS-E-ST-70-41C 6.20); a sensor reading is not one | the console shows success for a set that does nothing lasting | probe P4 | defect |
| PUS-11 | Time field | CUC 4+2 octets with an implicit P-field (J2000 epoch) | the time field format is a mission choice (7.4.3.1); CUC per CCSDS 301.0-B [to confirm] | conformant | static | info |

## Checks

- **pass** vector TC[17,1] EOSAT-1 (S7 5-1): octets equal
- **pass** spacepackets reads TC[17,1] EOSAT-1 (S7 5-1): {'apid': 1, 'seq': 1, 'type': 1, 'data_len': 4, 'packet_len': 11, 'crc_ok': True, 'pus_version': 'PUS_C'}
- **pass** vector TM[3,25] SID 11 beacon (S7 5-27): octets equal
- **pass** spacepackets reads TM[3,25] SID 11 beacon (S7 5-27): {'apid': 2, 'seq': 1, 'type': 0, 'data_len': 22, 'packet_len': 29, 'crc_ok': True, 'pus_version': 'PUS_A'}
- **pass** vector TC[17,1] PUS-C (spacepackets example): octets equal
- **pass** spacepackets reads TC[17,1] PUS-C (spacepackets example): {'apid': 1, 'seq': 0, 'type': 1, 'data_len': 6, 'packet_len': 13, 'crc_ok': True, 'pus_version': 'PUS_C'}
- **pass** vector TM[17,2] PUS-C, no time (spacepackets example): octets equal
- **pass** spacepackets reads TM[17,2] PUS-C, no time (spacepackets example): {'apid': 1, 'seq': 0, 'type': 0, 'data_len': 8, 'packet_len': 15, 'crc_ok': True, 'pus_version': 'PUS_C'}
- **pass** vector TM[1,1] for TC seq 100 (EOSAT-1): 21 octets
- **pass** spacepackets reads TM[1,1] for TC seq 100 (EOSAT-1): {'apid': 1, 'seq': 7, 'type': 0, 'data_len': 14, 'packet_len': 21, 'crc_ok': True, 'pus_version': 'PUS_A'}
- **pass** vector HK_REQUEST(sid=1) EOSAT-1: 13 octets
- **pass** spacepackets reads HK_REQUEST(sid=1) EOSAT-1: {'apid': 1, 'seq': 2, 'type': 1, 'data_len': 6, 'packet_len': 13, 'crc_ok': True, 'pus_version': 'PUS_C'}
- **pass** vector EOSAT-1 TM read with the PUS-C profile shows PUS-01: problems as expected: TM PUS version 1, profile pus-c expects 2
- **pass** spacepackets reads EOSAT-1 TM read with the PUS-C profile shows PUS-01: {'apid': 2, 'seq': 1, 'type': 0, 'data_len': 22, 'packet_len': 29, 'crc_ok': True, 'pus_version': 'PUS_A'}
- **pass** vector Corrupted CRC is detected: problems as expected: CRC mismatch
- **pass** spacepackets reads Corrupted CRC is detected: {'apid': 1, 'seq': 1008, 'type': 1, 'data_len': 4, 'packet_len': 11, 'crc_ok': False, 'pus_version': "unreadable: b'\\x18\\x01\\xc3\\xf0\\x00\\x04 \\x11\\x01\\x00\\x00'"}

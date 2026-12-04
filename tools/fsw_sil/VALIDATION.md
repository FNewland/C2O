# c2o_fsw_sil validation cases

Written by `c2o-fsw_sil validate --document` (c2o_fsw_sil 0.1.0). Benchmarks: 12/12 pass. spacepackets: 0.32.0.

Status column: **V** = source read and confirmed with WebFetch on 2026-12-04; **consistency** = agreement with a number a C2O volume already publishes in its NUMBERS.md.

## 1. Benchmark files (`benchmarks/*.yaml`)

| Case | Expected | Computed | Tolerance | Result | Source (status, checked) |
|---|---|---|---|---|---|
| CRC-16 verification sequence 1 (data 00 00 -> 0x1D0F) | 7439 | 7439 | ±0 | pass | ECSS-E-70-41A (30 January 2003), Annex A.1.5 verification data: 00 00 -> CRC 1D0F (polynomial x^16+x^12+x^5+1, preset all ones) (V, 2026-12-04) <https://redmine.oas.inaf.it/attachments/download/416/ECSS-E-70-41A(30Jan2003)-PUS.pdf> |
| CRC-16 verification sequence 2 (data 00 00 00 -> 0xCC9C) | 52380 | 52380 | ±0 | pass | ECSS-E-70-41A (30 January 2003), Annex A.1.5 verification data: 00 00 00 -> CRC CC9C (polynomial x^16+x^12+x^5+1, preset all ones) (V, 2026-12-04) <https://redmine.oas.inaf.it/attachments/download/416/ECSS-E-70-41A(30Jan2003)-PUS.pdf> |
| CRC-16 verification sequence 3 (data AB CD EF 01 -> 0x04A2) | 1186 | 1186 | ±0 | pass | ECSS-E-70-41A (30 January 2003), Annex A.1.5 verification data: AB CD EF 01 -> CRC 04A2 (polynomial x^16+x^12+x^5+1, preset all ones) (V, 2026-12-04) <https://redmine.oas.inaf.it/attachments/download/416/ECSS-E-70-41A(30Jan2003)-PUS.pdf> |
| CRC-16 verification sequence 4 (data 14 56 F8 9A 00 01 -> 0x7FD5) | 32725 | 32725 | ±0 | pass | ECSS-E-70-41A (30 January 2003), Annex A.1.5 verification data: 14 56 F8 9A 00 01 -> CRC 7FD5 (polynomial x^16+x^12+x^5+1, preset all ones) (V, 2026-12-04) <https://redmine.oas.inaf.it/attachments/download/416/ECSS-E-70-41A(30Jan2003)-PUS.pdf> |
| CRC-16/IBM-3740 (alias CCITT-FALSE) check value over "123456789" -> 0x29B1 | 10673 | 10673 | ±0 | pass | G. Cook, Catalogue of parametrised CRC algorithms, CRC-16/IBM-3740: width=16 poly=0x1021 init=0xffff refin=false refout=false xorout=0x0000 check=0x29b1 (V, 2026-12-04) <https://reveng.sourceforge.io/crc-catalogue/16.htm> |
| EOSAT-1 beacon TM[3,25] SID 11, APID 2, seq 1, CUC 849312000.5, 29.6 V, 63.4 % -> CRC 0x3D15 | 15637 | 15637 | ±0 | pass | consistency with books/S7-flight-software NUMBERS.md 5-27 (29-octet dump 08 02 C0 01 00 16 10 03 19 32 9F 79 00 80 00 00 0B 0B 90 18 C4 00 00 02 00 00 01 3D 15, built by the simulator's TMBuilder) (consistency, 2026-12-04) |
| EOSAT-1 HK_EPS TM[3,25] SID 1 packet length | 105 | 105 | ±0 | pass | consistency with books/S7-flight-software NUMBERS.md (per-SID packet sizes: SID 1 105 octets every 1 s) (consistency, 2026-12-04) |
| EOSAT-1 HK_EPS SID 1 packet rate at 1 s | 840 | 840 | ±1e-09 | pass | consistency with books/S7-flight-software NUMBERS.md (SID 1 share of total: 840 / 1755.4 bit/s) (consistency, 2026-12-04) |
| EOSAT-1 TC[17,1], APID 1, seq 1 -> 18 01 C0 01 00 04 20 11 01 7A 41 (CRC 0x7A41) | 31297 | 31297 | ±0 | pass | consistency with books/S7-flight-software NUMBERS.md 5-1 (octets from the simulator's build_tc_packet) (consistency, 2026-12-04) |
| EOSAT-1 TC[17,1] length | 11 | 11 | ±0 | pass | consistency with books/S7-flight-software NUMBERS.md 5-1 (11 octets) (consistency, 2026-12-04) |
| PUS-C ping TC[17,1], APID 1, seq 0, all ack flags -> CRC 0x161D (pus-c profile) | 5661 | 5661 | ±0 | pass | spacepackets (Apache-2.0) documentation, Examples, ECSS PUS packets: PusTc(service=17, subservice=1, apid=0x01) packs to [18,01,c0,00,00,06,2f,11,01,00,00,16,1d] (V, 2026-12-04) <https://spacepackets.readthedocs.io/en/latest/examples.html> |
| PUS-C ping reply TM[17,2], APID 1, seq 0, empty time field -> CRC 0x86D7 (pus-c-notime profile) | 34519 | 34519 | ±0 | pass | spacepackets (Apache-2.0) documentation, Examples, ECSS PUS packets: ping reply [17,2] packs to [08,01,c0,00,00,08,20,11,02,00,00,00,00,86,d7] (V, 2026-12-04) <https://spacepackets.readthedocs.io/en/latest/examples.html> |

## 2. Independent-route checks (tests)

| # | Quantity | Check | Result | Test |
|---|---|---|---|---|
| 1 | CRC-16 (four ECSS vectors, check value, residue) | table-driven CRC vs `binascii.crc_hqx` (stdlib bitwise CRC-CCITT) | exact | `test_fsw_sil_packets.py::test_crc_ecss_annex_a_vectors_two_routes` |
| 2 | PUS-C TC octets | this codec vs spacepackets `PusTc.pack()` for three sequence counts and data lengths | exact | `test_fsw_sil_packets.py::test_spacepackets_cross_check` |
| 3 | EOSAT-1 TC, TM[3,25] SID 1, TM[1,1], [1,7], [1,8], [20,2], [17,2] octets | this codec vs the simulator's own builders (`build_tc_packet`, `TMBuilder`) run in a separate Python process | exact | `test_fsw_sil_sim.py::test_octets_equal_to_the_simulators_builders` |
| 4 | SID 1 data field | `HkStructure.pack` vs a hand `struct` route from the YAML rows; saturation at the field limits | exact | `test_fsw_sil_obsw.py::test_hk_pack_matches_independent_struct_route` |
| 5 | SID 1 packet length 105 octets | sum of pack formats vs packets captured on the simulator's TM port vs spacepackets `packet_len` | exact | `test_fsw_sil_sim.py::test_captured_simulator_tm_conforms_and_decodes`, `test_fsw_sil_packets.py::test_spacepackets_cross_check` |
| 6 | Sensor decode in proxy mode | decode then re-encode every SID 1 packet of the simulator; count of differing packets | 0 differ | `test_fsw_sil_sim.py::test_sil_proxy_com001_and_pus_services` |
| 7 | Fixed overheads (TM 17/21, TC 11/13 octets) | closed form (6 + secondary header + 2) vs length of an empty built packet | exact | `test_fsw_sil_packets.py::test_overhead_closed_form` |
| 8 | HK rates and the PUS-C increment | octets x 8 / interval vs closed form 4 octets x 8 / interval per SID | exact | `test_fsw_sil_cases_cli.py::test_budget_example` |
| 9 | Verification sequences and checked telemetry | SIL run with the external OBSW vs the same steps on the simulator's own model (WE15.3) | 8/8 identical | `test_fsw_sil_sim.py::test_we15_3_comparison_identical` |
| 10 | EOSAT-1 TM PUS version | own parser vs spacepackets `peek_pus_packet_info` (reads PUS-A) | agree | `test_fsw_sil_packets.py::test_spacepackets_cross_check` |
| 11 | CUC time field | own `cuc_pack` vs the octets of S7 NUMBERS 5-27 (`32 9F 79 00 80 00`) | exact | `test_fsw_sil_packets.py::test_cuc_round_trip_and_bounds` |

## 3. EOSAT-1 numbers the tool reproduces

| Volume number | Value in the volume | Tool | Where |
|---|---|---|---|
| S7 5-1 TC[17,1] | `18 01 C0 01 00 04 20 11 01 7A 41`, 11 octets | same | `packets.build_tc`, benchmark `s7_tc17_1_*` |
| S7 5-27 SID 11 problem dump | 29 octets ending `3D 15` | same | benchmark `s7_sid11_beacon_crc`, `compat_eosat1_pus.yaml` |
| S7 per-SID sizes, SID 1 | 105 octets every 1 s, 840 bit/s | same | `budget_eps_hk.yaml` |
| S7 H1b boot-set HK (SIDs 1, 11) | 847.7 bit/s, 97.6 % of SAFE as channel bits | 847.73 bit/s at the packet layer (84.8 % of SAFE); 880.8 bit/s with PUS-C headers | `budget_eps_hk.yaml` |
| S7 WE15.3 (specified, not run in the volume) | "identical verification reports and identical checked telemetry" | 8/8 steps identical | `sil_we15_3_compare.yaml` |
| COM-001 rev 2.0 steps 1, 2, 7 | 5 TC lines and 6 Verify lines; 5 Verify lines convert to 9 telemetry checks, the "back to its entry value" line stays an operator check | 9 checks, all pass | `sil_com001_eps_checkout.yaml` |

## 4. SIL runs

Recorded with Python 3.13, the checkout's `sim/` run as a separate process at x4 speed on a
loopback address of its own:

| Case | Mode | Steps | Result |
|---|---|---|---|
| `sil_com001_eps_checkout.yaml` | proxy (no simulator change) | 18 | 18 pass |
| `sil_com001_eps_checkout.yaml` | replace (patched copy, `sim_patch/`) | 18 | 18 pass |
| `sil_we15_3_compare.yaml` | proxy + reference | 8 | 8 identical |
| `sil_pus_probes.yaml` | reference | 8 | findings PUS-07 to PUS-10 reproduced |

The TC to TM[1,1] wall time is printed as an `estimated` NUMBERS row by each run: it measures this
host and the simulator's 1 Hz tick, not the flight software, and is an engineering estimate. In
proxy mode an owned TC is answered in milliseconds; a TC forwarded to the simulator waits for its
next tick (up to 1 s of wall time).

## 5. PUS compatibility findings (`c2o-fsw_sil findings`)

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

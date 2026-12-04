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

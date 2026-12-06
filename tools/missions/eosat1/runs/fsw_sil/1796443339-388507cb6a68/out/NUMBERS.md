| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| TM[3,25] SID 1 packet length (eosat1) | 105 | octet | calculated | c2o_fsw_sil | 0.1.0 | 61c4b52b4a01 | 2026-12-05 | sum of pack formats + headers; checked against the simulator's packets (test_fsw_sil_sim.py) and S7 NUMBERS |
| TM[3,25] SID 1 rate (eosat1) | 840 | bit/s | calculated | c2o_fsw_sil | 0.1.0 | 922f98e8b318 | 2026-12-05 | octets x 8 / interval |
| TM[3,25] SID 1 packet length (pus-c) | 109 | octet | calculated | c2o_fsw_sil | 0.1.0 | efac3133e309 | 2026-12-05 | sum of pack formats + headers; checked against the simulator's packets (test_fsw_sil_sim.py) and S7 NUMBERS |
| TM[3,25] SID 1 rate (pus-c) | 872 | bit/s | calculated | c2o_fsw_sil | 0.1.0 | fb16031ee655 | 2026-12-05 | octets x 8 / interval |
| TM[3,25] SID 11 packet length (eosat1) | 29 | octet | calculated | c2o_fsw_sil | 0.1.0 | e86aaa92c06a | 2026-12-05 | sum of pack formats + headers; checked against the simulator's packets (test_fsw_sil_sim.py) and S7 NUMBERS |
| TM[3,25] SID 11 rate (eosat1) | 7.73333 | bit/s | calculated | c2o_fsw_sil | 0.1.0 | 75d9d6a6dc13 | 2026-12-05 | octets x 8 / interval |
| TM[3,25] SID 11 packet length (pus-c) | 33 | octet | calculated | c2o_fsw_sil | 0.1.0 | 24bed72bba48 | 2026-12-05 | sum of pack formats + headers; checked against the simulator's packets (test_fsw_sil_sim.py) and S7 NUMBERS |
| TM[3,25] SID 11 rate (pus-c) | 8.8 | bit/s | calculated | c2o_fsw_sil | 0.1.0 | 96c2b9ae1cb2 | 2026-12-05 | octets x 8 / interval |
| HK total of SIDs [1, 11] (eosat1) | 847.733 | bit/s | calculated | c2o_fsw_sil | 0.1.0 | 8ce4ae4ca6e2 | 2026-12-05 | sum of per-SID rates |
| HK total of SIDs [1, 11] (pus-c) | 880.8 | bit/s | calculated | c2o_fsw_sil | 0.1.0 | e62f8070e7bb | 2026-12-05 | sum of per-SID rates |
| Extra HK rate of full PUS-C headers | 33.0667 | bit/s | calculated | c2o_fsw_sil | 0.1.0 | 0f40a164aebb | 2026-12-05 | 4 octets x 8 / interval per SID (closed form) |

| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |
|---|---|---|---|---|---|---|---|---|
| Harness conductors / shields / connectors | 73 / 19 / 22 |  | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | count of the wiring list |
| Harness conductor length, total | 21.9959 | m | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | sum of routed lengths; WireViz BOM total is the second route |
| Harness mass, total | 0.157975 | kg | estimated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | conductor mass checked against NIST HB100 Table 12 (conductor mass from the AWG law and copper density (NIST HB100); insulation, shields, coax, connectors and ties are engineering estimates (data/parts.yaml)) |
| PWR_obc round-trip drop (24 AWG, 60 C) | 12.2642 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| PWR_ttc_rx round-trip drop (24 AWG, 60 C) | 3.48416 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| PWR_ttc_tx round-trip drop (24 AWG, 60 C) | 22.5445 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| PWR_payload round-trip drop (24 AWG, 60 C) | 10.6664 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| PWR_fpa_cooler round-trip drop (24 AWG, 60 C) | 29.7181 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| PWR_htr_bat round-trip drop (24 AWG, 60 C) | 16.0873 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| PWR_htr_obc round-trip drop (24 AWG, 60 C) | 8.04367 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| PWR_aocs_wheels round-trip drop (24 AWG, 60 C) | 22.7193 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| PWR_prop round-trip drop (24 AWG, 60 C) | 58.3807 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| RF_sband_patch_zenith feed loss | 0.4508 | dB | estimated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | alpha L + 2 x connector loss (coax loss per metre and connector loss are books/S8 assumptions) |
| RF_sband_patch_nadir feed loss | 0.7533 | dB | estimated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | alpha L + 2 x connector loss (coax loss per metre and connector loss are books/S8 assumptions) |
| RF_uhf_dipole feed loss | 0.42 | dB | estimated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | alpha L + 2 x connector loss (coax loss per metre and connector loss are books/S8 assumptions) |
| PWR5_ST1 round-trip drop (24 AWG, 60 C) | 10.816 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 95 mV |
| PWR5_ST2 round-trip drop (24 AWG, 60 C) | 10.816 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 95 mV |
| PWR5_GPS round-trip drop (24 AWG, 60 C) | 10.7972 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 95 mV |
| BW_PY round-trip drop (24 AWG, 60 C) | 80.9439 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| BW_MY round-trip drop (24 AWG, 60 C) | 80.9439 | mV | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | I R' 2L by hand; allocation 240 mV |
| Harness DWV test level | 707 | V dc | calculated | c2o_harness | 0.1.0 | 6fc59aea1830 | 2026-12-05 | least of NASA-STD-8739.4A 18.3.4a and the datasheet DWVs |

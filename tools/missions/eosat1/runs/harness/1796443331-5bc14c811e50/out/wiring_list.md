# EOSAT-1 PFM harness, P1 baseline

## Wiring list (pin to pin)

| Wire | Net | Role | From | To | AWG | Colour | Length (m) | Bundle N | Pair / shield |
|---|---|---|---|---|---|---|---|---|---|
| W001 | PWR_obc | supply | PDM.J1:28 | OBC.J1:1 | 24 | RD | 0.252 | 29 | TP |
| W002 | PWR_obc | return | PDM.J1:19 | OBC.J1:8 | 24 | BK | 0.252 | 29 | TP |
| W003 | PWR_ttc_rx | supply | PDM.J1:33 | TTC.J1:6 | 24 | RD | 0.286 | 29 | TP |
| W004 | PWR_ttc_rx | return | PDM.J1:17 | TTC.J1:4 | 24 | BK | 0.286 | 29 | TP |
| W005 | PWR_ttc_tx | supply | PDM.J1:22 | TTC.J1:1 | 24 | RD | 0.286 | 29 | TP |
| W006 | PWR_ttc_tx | return | PDM.J1:18 | TTC.J1:8 | 24 | BK | 0.286 | 29 | TP |
| W007 | PWR_payload | supply | PDM.J1:9 | PL.J1:6 | 24 | RD | 0.283 | 25 | TP |
| W008 | PWR_payload | return | PDM.J1:12 | PL.J1:4 | 24 | BK | 0.283 | 25 | TP |
| W009 | PWR_fpa_cooler | supply | PDM.J1:21 | PL.J1:1 | 24 | RD | 0.283 | 25 | TP |
| W010 | PWR_fpa_cooler | return | PDM.J1:7 | PL.J1:8 | 24 | BK | 0.283 | 25 | TP |
| W011 | PWR_htr_bat | supply | PDM.J1:4 | BAT.J1:1 | 24 | RD | 0.252 | 25 | TP |
| W012 | PWR_htr_bat | return | PDM.J1:37 | BAT.J1:8 | 24 | BK | 0.252 | 25 | TP |
| W013 | PWR_htr_obc | supply | PDM.J1:29 | OBC.J1:6 | 24 | RD | 0.252 | 29 | TP |
| W014 | PWR_htr_obc | return | PDM.J1:13 | OBC.J1:4 | 24 | BK | 0.252 | 29 | TP |
| W015 | PWR_aocs_wheels | supply | PDM.J1:20 | ADCS.J1:1 | 24 | RD | 0.206 | 2 | TP |
| W016 | PWR_aocs_wheels | return | PDM.J1:6 | ADCS.J1:11 | 24 | BK | 0.206 | 2 | TP |
| W017 | PWR_prop | supply | PDM.J1:1 | PROP.J1:1 | 24 | RD | 0.286 | 14 | TP |
| W018 | PWR_prop | supply | PDM.J1:2 | PROP.J1:2 | 24 | RD | 0.286 | 14 | TP |
| W019 | PWR_prop | supply | PDM.J1:3 | PROP.J1:3 | 24 | RD | 0.286 | 14 | TP |
| W020 | PWR_prop | return | PDM.J1:24 | PROP.J1:16 | 24 | BK | 0.286 | 14 | TP |
| W021 | PWR_prop | return | PDM.J1:25 | PROP.J1:17 | 24 | BK | 0.286 | 14 | TP |
| W022 | PWR_prop | return | PDM.J1:26 | PROP.J1:18 | 24 | BK | 0.286 | 14 | TP |
| W023 | RF_sband_patch_zenith | core | TTC.J2:1 | ANT_Z.J1:1 | coax | BN | 0.251 | 10 | coax |
| W024 | RF_sband_patch_nadir | core | TTC.J3:1 | ANT_N.J1:1 | coax | BN | 0.553 | 29 | coax |
| W025 | RF_uhf_dipole | core | TTC.J4:1 | ANT_U.J1:1 | coax | BN | 0.220 | 10 | coax |
| W026 | CAN_A | H | PL.J2:1 | PROP.J1:4 | 26 | WH | 0.374 | 25 | TP/S |
| W027 | CAN_A | L | PL.J2:2 | PROP.J1:5 | 26 | BU | 0.374 | 25 | TP/S |
| W028 | CAN_A | H | PROP.J1:6 | PDM.J2:1 | 26 | WH | 0.297 | 14 | TP/S |
| W029 | CAN_A | L | PROP.J1:7 | PDM.J2:2 | 26 | BU | 0.297 | 14 | TP/S |
| W030 | CAN_A | H | PDM.J2:3 | ADCS.J2:1 | 26 | WH | 0.206 | 2 | TP/S |
| W031 | CAN_A | L | PDM.J2:4 | ADCS.J2:2 | 26 | BU | 0.206 | 2 | TP/S |
| W032 | CAN_A | H | ADCS.J2:3 | OBC.J2:1 | 26 | WH | 0.275 | 29 | TP/S |
| W033 | CAN_A | L | ADCS.J2:4 | OBC.J2:2 | 26 | BU | 0.275 | 29 | TP/S |
| W034 | CAN_A | H | OBC.J2:3 | GPS.J1:2 | 26 | WH | 0.206 | 2 | TP/S |
| W035 | CAN_A | L | OBC.J2:4 | GPS.J1:3 | 26 | BU | 0.206 | 2 | TP/S |
| W036 | CAN_A | H | GPS.J1:4 | TTC.J1:2 | 26 | WH | 0.263 | 17 | TP/S |
| W037 | CAN_A | L | GPS.J1:5 | TTC.J1:3 | 26 | BU | 0.263 | 17 | TP/S |
| W038 | CAN_B | H | PL.J2:3 | PROP.J1:8 | 26 | WH | 0.374 | 25 | TP/S |
| W039 | CAN_B | L | PL.J2:4 | PROP.J1:9 | 26 | BU | 0.374 | 25 | TP/S |
| W040 | CAN_B | H | PROP.J1:10 | PDM.J2:5 | 26 | WH | 0.297 | 14 | TP/S |
| W041 | CAN_B | L | PROP.J1:11 | PDM.J2:6 | 26 | BU | 0.297 | 14 | TP/S |
| W042 | CAN_B | H | PDM.J2:7 | ADCS.J2:5 | 26 | WH | 0.206 | 2 | TP/S |
| W043 | CAN_B | L | PDM.J2:8 | ADCS.J2:6 | 26 | BU | 0.206 | 2 | TP/S |
| W044 | CAN_B | H | ADCS.J2:7 | OBC.J2:5 | 26 | WH | 0.275 | 29 | TP/S |
| W045 | CAN_B | L | ADCS.J2:8 | OBC.J2:6 | 26 | BU | 0.275 | 29 | TP/S |
| W046 | CAN_B | H | OBC.J2:7 | GPS.J1:6 | 26 | WH | 0.206 | 2 | TP/S |
| W047 | CAN_B | L | OBC.J2:8 | GPS.J1:7 | 26 | BU | 0.206 | 2 | TP/S |
| W048 | CAN_B | H | GPS.J1:8 | TTC.J1:5 | 26 | WH | 0.263 | 17 | TP/S |
| W049 | CAN_B | L | GPS.J1:15 | TTC.J1:9 | 26 | BU | 0.263 | 17 | TP/S |
| W050 | PL_CMD | A | OBC.J2:9 | PL.J2:5 | 26 | WH | 0.351 | 29 | TP/S |
| W051 | PL_CMD | B | OBC.J2:10 | PL.J2:9 | 26 | YE | 0.351 | 29 | TP/S |
| W052 | PL_TLM | A | PL.J2:6 | OBC.J2:11 | 26 | WH | 0.351 | 29 | TP/S |
| W053 | PL_TLM | B | PL.J2:7 | OBC.J2:21 | 26 | YE | 0.351 | 29 | TP/S |
| W054 | ST1_LINK | A | ADCS.J2:9 | ST1.J1:2 | 26 | WH | 0.341 | 29 | TP/S |
| W055 | ST1_LINK | B | ADCS.J2:10 | ST1.J1:3 | 26 | YE | 0.341 | 29 | TP/S |
| W056 | ST2_LINK | A | ADCS.J2:11 | ST2.J1:2 | 26 | WH | 0.341 | 29 | TP/S |
| W057 | ST2_LINK | B | ADCS.J2:12 | ST2.J1:3 | 26 | YE | 0.341 | 29 | TP/S |
| W058 | PWR5_ST1 | supply | ADCS.J1:7 | ST1.J1:1 | 24 | RD | 0.329 | 29 | TP |
| W059 | PWR5_ST1 | return | ADCS.J1:12 | ST1.J1:8 | 24 | BK | 0.329 | 29 | TP |
| W060 | PWR5_ST2 | supply | ADCS.J1:8 | ST2.J1:1 | 24 | RD | 0.329 | 29 | TP |
| W061 | PWR5_ST2 | return | ADCS.J1:3 | ST2.J1:8 | 24 | BK | 0.329 | 29 | TP |
| W062 | PWR5_GPS | supply | ADCS.J1:6 | GPS.J1:1 | 24 | RD | 0.263 | 29 | TP |
| W063 | PWR5_GPS | return | ADCS.J1:4 | GPS.J1:11 | 24 | BK | 0.263 | 29 | TP |
| W064 | BAT_TEMP | sig | BAT.J1:2 | OBC.J2:12 | 26 | WH | 0.297 | 29 | TP |
| W065 | BAT_TEMP | rtn | BAT.J1:3 | OBC.J2:13 | 26 | BK | 0.297 | 29 | TP |
| W066 | BW_PY | cmd | PDM.J1:10 | WING_PY.J1:1 | 24 | OG | 0.415 | 25 | TP |
| W067 | BW_PY | rtn | PDM.J1:31 | WING_PY.J1:8 | 24 | BK | 0.415 | 25 | TP |
| W068 | BW_MY | cmd | PDM.J1:15 | WING_MY.J1:1 | 24 | OG | 0.415 | 25 | TP |
| W069 | BW_MY | rtn | PDM.J1:36 | WING_MY.J1:8 | 24 | BK | 0.415 | 25 | TP |
| W070 | DEP_PY | sig | WING_PY.J1:2 | PDM.J2:9 | 26 | WH | 0.427 | 25 | TP |
| W071 | DEP_PY | rtn | WING_PY.J1:3 | PDM.J2:10 | 26 | BK | 0.427 | 25 | TP |
| W072 | DEP_MY | sig | WING_MY.J1:2 | PDM.J2:11 | 26 | WH | 0.427 | 25 | TP |
| W073 | DEP_MY | rtn | WING_MY.J1:3 | PDM.J2:12 | 26 | BK | 0.427 | 25 | TP |

*[TO CONFIRM] a connector rating of status C is used*

## Findings

- **TRIP-PWR_obc** PWR_obc: the trip of 2 A is above the derated current 1.53 A of its 24 AWG conductor in a bundle of 29; a fault current between the two is not cleared (books/D4 finding D4-DR-13).
- **TRIP-PWR_payload** PWR_payload: the trip of 2.5 A is above the derated current 1.53 A of its 24 AWG conductor in a bundle of 25; a fault current between the two is not cleared (books/D4 finding D4-DR-13).
- **RF-RF_sband_patch_nadir** RF_sband_patch_nadir: the feed loss 0.75 dB over 0.553 m of coax and two connectors exceeds the 0.50 dB allocation (books/S8 extensions E4, E10: runs under 0.3 m); move the transceiver or the antenna, or re-allocate the loss.

## Checks

- **pass** PWR_obc: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.250 A, derated 1.528 A, bundle N 29
- **pass** PWR_obc: round-trip drop within the allocation: 12.3 mV <= 240 mV
- **FAIL** PWR_obc: trip 2 A coordinated with the wire: derated current 1.53 A (msfc, 150 C wire, bundle N 29)
- **pass** PWR_obc: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** PWR_ttc_rx: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.062 A, derated 1.528 A, bundle N 29
- **pass** PWR_ttc_rx: round-trip drop within the allocation: 3.5 mV <= 240 mV
- **pass** PWR_ttc_rx: trip 0.3 A coordinated with the wire: derated current 1.53 A (msfc, 150 C wire, bundle N 29)
- **pass** PWR_ttc_rx: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** PWR_ttc_tx: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.404 A, derated 1.528 A, bundle N 29
- **pass** PWR_ttc_tx: round-trip drop within the allocation: 22.5 mV <= 240 mV
- **pass** PWR_ttc_tx: trip 1 A coordinated with the wire: derated current 1.53 A (msfc, 150 C wire, bundle N 29)
- **pass** PWR_ttc_tx: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** PWR_payload: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.194 A, derated 1.528 A, bundle N 25
- **pass** PWR_payload: round-trip drop within the allocation: 10.7 mV <= 240 mV
- **FAIL** PWR_payload: trip 2.5 A coordinated with the wire: derated current 1.53 A (msfc, 150 C wire, bundle N 25)
- **pass** PWR_payload: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** PWR_fpa_cooler: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.540 A, derated 1.528 A, bundle N 25
- **pass** PWR_fpa_cooler: round-trip drop within the allocation: 29.7 mV <= 240 mV
- **pass** PWR_fpa_cooler: trip 1 A coordinated with the wire: derated current 1.53 A (msfc, 150 C wire, bundle N 25)
- **pass** PWR_fpa_cooler: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** PWR_htr_bat: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.328 A, derated 1.528 A, bundle N 25
- **pass** PWR_htr_bat: round-trip drop within the allocation: 16.1 mV <= 240 mV
- **pass** PWR_htr_bat: trip 0.5 A coordinated with the wire: derated current 1.53 A (msfc, 150 C wire, bundle N 25)
- **pass** PWR_htr_bat: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** PWR_htr_obc: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.164 A, derated 1.528 A, bundle N 29
- **pass** PWR_htr_obc: round-trip drop within the allocation: 8.0 mV <= 240 mV
- **pass** PWR_htr_obc: trip 0.3 A coordinated with the wire: derated current 1.53 A (msfc, 150 C wire, bundle N 29)
- **pass** PWR_htr_obc: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** PWR_aocs_wheels: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.566 A, derated 2.946 A, bundle N 2
- **pass** PWR_aocs_wheels: round-trip drop within the allocation: 22.7 mV <= 240 mV
- **pass** PWR_aocs_wheels: trip 0.8 A coordinated with the wire: derated current 2.95 A (msfc, 150 C wire, bundle N 2)
- **pass** PWR_aocs_wheels: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** PWR_prop: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 1.047 A, derated 1.637 A, bundle N 14
- **pass** PWR_prop: round-trip drop within the allocation: 58.4 mV <= 240 mV
- **pass** PWR_prop: trip 4 A coordinated with the wire: derated current 1.64 A (msfc, 150 C wire, bundle N 14)
- **pass** PWR_prop: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** RF_sband_patch_zenith: feed loss within the allocation: 0.45 dB <= 0.50 dB (0.251 m of coax and two connectors)
- **FAIL** RF_sband_patch_nadir: feed loss within the allocation: 0.75 dB <= 0.50 dB (0.553 m of coax and two connectors)
- **pass** RF_uhf_dipole: feed loss within the allocation: 0.42 dB <= 0.50 dB (0.220 m of coax and two connectors)
- **pass** CAN_A: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 29
- **pass** CAN_A: length within the interface limit: 1.62 m <= 20 m
- **pass** CAN_B: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 29
- **pass** CAN_B: length within the interface limit: 1.62 m <= 20 m
- **pass** PL_CMD: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 29
- **pass** PL_CMD: length within the interface limit: 0.35 m <= 16 m
- **pass** PL_TLM: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 29
- **pass** PL_TLM: length within the interface limit: 0.35 m <= 16 m
- **pass** ST1_LINK: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 29
- **pass** ST1_LINK: length within the interface limit: 0.34 m <= 16 m
- **pass** ST2_LINK: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 29
- **pass** ST2_LINK: length within the interface limit: 0.34 m <= 16 m
- **pass** PWR5_ST1: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.168 A, derated 1.528 A, bundle N 29
- **pass** PWR5_ST1: round-trip drop within the allocation: 10.8 mV <= 95 mV
- **pass** PWR5_ST1: wire voltage derating (msfc): wire DWV 1500 V >= 10.5 V (2 x 5.2 V) [TO CONFIRM wire rating]
- **pass** PWR5_ST2: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.168 A, derated 1.528 A, bundle N 29
- **pass** PWR5_ST2: round-trip drop within the allocation: 10.8 mV <= 95 mV
- **pass** PWR5_ST2: wire voltage derating (msfc): wire DWV 1500 V >= 10.5 V (2 x 5.2 V) [TO CONFIRM wire rating]
- **pass** PWR5_GPS: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 0.211 A, derated 1.528 A, bundle N 29
- **pass** PWR5_GPS: round-trip drop within the allocation: 10.8 mV <= 95 mV
- **pass** PWR5_GPS: wire voltage derating (msfc): wire DWV 1500 V >= 10.5 V (2 x 5.2 V) [TO CONFIRM wire rating]
- **pass** BAT_TEMP: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 29
- **pass** BW_PY: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 1.000 A, derated 1.528 A, bundle N 25
- **pass** BW_PY: round-trip drop within the allocation: 80.9 mV <= 240 mV
- **pass** BW_PY: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** BW_MY: gauge found (24 AWG, set by the thinnest gauge allowed): current per wire 1.000 A, derated 1.528 A, bundle N 25
- **pass** BW_MY: round-trip drop within the allocation: 80.9 mV <= 240 mV
- **pass** BW_MY: wire voltage derating (msfc): wire DWV 1500 V >= 68.0 V (2 x 34.0 V) [TO CONFIRM wire rating]
- **pass** DEP_PY: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 25
- **pass** DEP_MY: gauge found (26 AWG, set by the thinnest gauge allowed): current per wire 0.000 A, derated 1.105 A, bundle N 25
- **pass** PL.J1: pin allocation (micro-d 9): 4 used, 5 spare, 1 keep-out
- **pass** PL.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** PL.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** PL.J1: contact current derating: 0.540 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** PL.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** PL.J2: pin allocation (micro-d 9): 8 used, 1 spare, 0 keep-out
- **pass** PL.J2: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** PL.J2: contact current derating: 0.000 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** PL.J2: wire size accepted by the contact: thickest wire 26 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** ST1.J1: pin allocation (micro-d 9): 4 used, 5 spare, 0 keep-out
- **pass** ST1.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** ST1.J1: contact working voltage: 5.2 V <= 150 V (25 % of the DWV 600 V)
- **pass** ST1.J1: contact current derating: 0.168 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** ST1.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** ST2.J1: pin allocation (micro-d 9): 4 used, 5 spare, 0 keep-out
- **pass** ST2.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** ST2.J1: contact working voltage: 5.2 V <= 150 V (25 % of the DWV 600 V)
- **pass** ST2.J1: contact current derating: 0.168 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** ST2.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** PROP.J1: pin allocation (micro-d 21): 14 used, 7 spare, 0 keep-out
- **pass** PROP.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** PROP.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** PROP.J1: contact current derating: 1.047 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** PROP.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** ANT_Z.J1: pin allocation (sma 1): 1 used, 0 spare, 0 keep-out
- **pass** ANT_N.J1: pin allocation (sma 1): 1 used, 0 spare, 0 keep-out
- **pass** ANT_U.J1: pin allocation (mmcx 1): 1 used, 0 spare, 0 keep-out
- **pass** BAT.J1: pin allocation (micro-d 9): 4 used, 5 spare, 0 keep-out
- **pass** BAT.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** BAT.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** BAT.J1: contact current derating: 0.328 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** BAT.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** PDM.J1: pin allocation (micro-d 37): 26 used, 11 spare, 9 keep-out
- **pass** PDM.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** PDM.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** PDM.J1: contact current derating: 1.047 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** PDM.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** PDM.J2: pin allocation (micro-d 15): 12 used, 3 spare, 0 keep-out
- **pass** PDM.J2: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** PDM.J2: contact current derating: 0.000 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** PDM.J2: wire size accepted by the contact: thickest wire 26 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** OBC.J1: pin allocation (micro-d 9): 4 used, 5 spare, 1 keep-out
- **pass** OBC.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** OBC.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** OBC.J1: contact current derating: 0.250 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** OBC.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** OBC.J2: pin allocation (micro-d 21): 14 used, 7 spare, 0 keep-out
- **pass** OBC.J2: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** OBC.J2: contact current derating: 0.000 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** OBC.J2: wire size accepted by the contact: thickest wire 26 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** TTC.J1: pin allocation (micro-d 9): 8 used, 1 spare, 1 keep-out
- **pass** TTC.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** TTC.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** TTC.J1: contact current derating: 0.404 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** TTC.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** TTC.J2: pin allocation (sma 1): 1 used, 0 spare, 0 keep-out
- **pass** TTC.J3: pin allocation (sma 1): 1 used, 0 spare, 0 keep-out
- **pass** TTC.J4: pin allocation (mmcx 1): 1 used, 0 spare, 0 keep-out
- **pass** ADCS.J1: pin allocation (micro-d 15): 8 used, 7 spare, 3 keep-out
- **pass** ADCS.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** ADCS.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** ADCS.J1: contact current derating: 0.566 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** ADCS.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** ADCS.J2: pin allocation (micro-d 15): 12 used, 3 spare, 0 keep-out
- **pass** ADCS.J2: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** ADCS.J2: contact current derating: 0.000 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** ADCS.J2: wire size accepted by the contact: thickest wire 26 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** GPS.J1: pin allocation (micro-d 15): 10 used, 5 spare, 0 keep-out
- **pass** GPS.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** GPS.J1: contact working voltage: 5.2 V <= 150 V (25 % of the DWV 600 V)
- **pass** GPS.J1: contact current derating: 0.211 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** GPS.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** WING_PY.J1: pin allocation (micro-d 9): 4 used, 5 spare, 0 keep-out
- **pass** WING_PY.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** WING_PY.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** WING_PY.J1: contact current derating: 1.000 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** WING_PY.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** WING_MY.J1: pin allocation (micro-d 9): 4 used, 5 spare, 0 keep-out
- **pass** WING_MY.J1: power and return separated (ECSS-Q-ST-30-11C 6.11.3a), pairs on touching contacts: no supply contact touches a return contact; every pair on touching contacts
- **pass** WING_MY.J1: contact working voltage: 34.0 V <= 150 V (25 % of the DWV 600 V)
- **pass** WING_MY.J1: contact current derating: 1.000 A <= 1.50 A (ECSS-Q-ST-30-11C Rev.2 Table 6-10: 50 % of 3 A)
- **pass** WING_MY.J1: wire size accepted by the contact: thickest wire 24 AWG, contact takes up to 24 AWG [TO CONFIRM contact part number]
- **pass** BAT_TEMP: core-to-core capacitance (ECSS-E-ST-50-14C): 30 pF <= 1000 pF (0.30 m x 100 pF/m, engineering estimate)
- **pass** DEP_PY: core-to-core capacitance (ECSS-E-ST-50-14C): 43 pF <= 1000 pF (0.43 m x 100 pF/m, engineering estimate)
- **pass** DEP_MY: core-to-core capacitance (ECSS-E-ST-50-14C): 43 pF <= 1000 pF (0.43 m x 100 pF/m, engineering estimate)
- **pass** Single-point ground: exactly one return-to-chassis link: ground link at PDM (books/S3 §10.4, hybrid scheme)
- **pass** Every other unit keeps its power return isolated from its case: 14 units isolated (books/S3 §10.4.2)
- **pass** PWR_obc: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR_ttc_rx: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR_ttc_tx: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR_payload: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR_fpa_cooler: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR_htr_bat: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR_htr_obc: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR_aocs_wheels: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR_prop: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR5_ST1: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR5_ST2: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** PWR5_GPS: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** BW_PY: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** BW_MY: dedicated return wire to the source: supply and return run as one pair between the same connectors
- **pass** Agrees with the expected value of PWR_fpa_cooler.worst_wire_A: 0.539568 against 0.54 (tolerance 0.0005) books/D4 Table 13.4 (15 W at the 27.8 V shed level)
- **pass** Agrees with the expected value of PWR_htr_bat.worst_wire_A: 0.327932 against 0.328 (tolerance 0.0005) books/D4 Table 13.4 (resistive at 34.0 V)
- **pass** Agrees with the expected value of PWR_prop.worst_wire_A: 1.04725 against 1.047 (tolerance 0.0005) simulation.yaml line_power_w.prop (82 W iodine EP at 26.1 V) on three paralleled 24 AWG wires; D4 Table 13.4 prints the former 14 W line

# EOSAT-1 PFM harness, P1 baseline

## Electrical interface control (nets)

| Net | Type | Ends | Class | Worst-case current (A) | Trip (A) | Contacts per conductor role | Twisted | Shielded | Source |
|---|---|---|---|---|---|---|---|---|---|
| PWR_obc | power | PDM -> OBC | power | 0.250 | 2 | 1 | yes | no | subsystems/eps.yaml:obc_power_w (blob 406c9d57ef) |
| PWR_ttc_rx | power | PDM -> TTC | power | 0.062 | 0.3 | 1 | yes | no | subsystems/eps.yaml:transponder_rx_power_w (blob 406c9d57ef) |
| PWR_ttc_tx | power | PDM -> TTC | power | 0.404 | 1 | 1 | yes | no | subsystems/eps.yaml:transponder_hi_power_w (blob 406c9d57ef) |
| PWR_payload | power | PDM -> PL | power | 0.194 | 2.5 | 1 | yes | no | subsystems/eps.yaml:payload_power_w (blob 406c9d57ef) |
| PWR_fpa_cooler | power | PDM -> PL | power | 0.540 | 1 | 1 | yes | no | subsystems/eps.yaml:fpa_cooler_power_w (blob 406c9d57ef) |
| PWR_htr_bat | heater | PDM -> BAT | power | 0.328 | 0.5 | 1 | yes | no | simulation.yaml:eps.line_power_w.htr_bat (blob 8e4c5b8304) |
| PWR_htr_obc | heater | PDM -> OBC | power | 0.164 | 0.3 | 1 | yes | no | simulation.yaml:eps.line_power_w.htr_obc (blob 8e4c5b8304) |
| PWR_aocs_wheels | power | PDM -> ADCS | power | 0.566 | 0.8 | 1 | yes | no | subsystems/aocs.yaml:control.modes.FINE_POINT.power_w |
| PWR_prop | power | PDM -> PROP | power | 3.142 | 4 | 3 | yes | no | simulation.yaml:eps.line_power_w.prop (blob 8e4c5b8304) |
| RF_sband_patch_zenith | rf | TTC -> ANT_Z | rf | 0.000 | - | 1 | no | yes | subsystems/ttc.yaml:sband_antennas[0] |
| RF_sband_patch_nadir | rf | TTC -> ANT_N | rf | 0.000 | - | 1 | no | yes | subsystems/ttc.yaml:sband_antennas[1] |
| RF_uhf_dipole | rf | TTC -> ANT_U | rf | 0.000 | - | 1 | no | yes | subsystems/ttc.yaml:beacon; geometry.yaml:antennas uhf_dipole |
| CAN_A | can | PL -> PROP -> PDM -> ADCS -> OBC -> GPS -> TTC | signal | 0.000 | - | 1 | yes | yes | books/S6 E6 (20 m at 1 Mbit/s from the bit timing); node list books/S6 Ch. 2 (TCS hosted by the OBC) |
| CAN_B | can | PL -> PROP -> PDM -> ADCS -> OBC -> GPS -> TTC | signal | 0.000 | - | 1 | yes | yes | books/S6 E6 |
| PL_CMD | rs422 | OBC -> PL | signal | 0.000 | - | 1 | yes | yes | books/S6 E6 (RS-422, 2 Mbit/s) |
| PL_TLM | rs422 | PL -> OBC | signal | 0.000 | - | 1 | yes | yes | books/S6 E6 |
| ST1_LINK | rs422 | ADCS -> ST1 | signal | 0.000 | - | 1 | yes | yes | [EXTENSION H-03] star tracker on RS-422 to the ADCS |
| ST2_LINK | rs422 | ADCS -> ST2 | signal | 0.000 | - | 1 | yes | yes | [EXTENSION H-03] |
| PWR5_ST1 | power | ADCS -> ST1 | power | 0.168 | - | 1 | yes | no | [EXTENSION H-04] half of the 1.6 W star tracker share (simulation.yaml comment) |
| PWR5_ST2 | power | ADCS -> ST2 | power | 0.168 | - | 1 | yes | no | [EXTENSION H-04] |
| PWR5_GPS | power | ADCS -> GPS | power | 0.211 | - | 1 | yes | no | [EXTENSION H-04] GPS 1.0 W (simulation.yaml comment) |
| BAT_TEMP | tsm | BAT -> OBC | signal | 0.000 | - | 1 | yes | no | [EXTENSION H-05] battery thermistor (eps.bat_temp 0x0102) |
| BW_PY | hpc | PDM -> WING_PY | power | 1.000 | - | 1 | yes | no | [EXTENSION H-05] burn-wire release (books/D4 X8); current [ASSUMPTION] |
| BW_MY | hpc | PDM -> WING_MY | power | 1.000 | - | 1 | yes | no | [EXTENSION H-05] |
| DEP_PY | bsm | WING_PY -> PDM | signal | 0.000 | - | 1 | yes | no | [EXTENSION H-05] deploy switch, eps.wing_status bit 0 (0x0144) |
| DEP_MY | bsm | WING_MY -> PDM | signal | 0.000 | - | 1 | yes | no | [EXTENSION H-05] eps.wing_status bit 1 |

## Connectors

| Connector | Family | Contacts | Used | Spare | Keep-out | Status |
|---|---|---|---|---|---|---|
| PL.J1 | micro-d | 9 | 4 | 5 | 1 | ok |
| PL.J2 | micro-d | 9 | 8 | 1 | 0 | ok |
| ST1.J1 | micro-d | 9 | 4 | 5 | 0 | ok |
| ST2.J1 | micro-d | 9 | 4 | 5 | 0 | ok |
| PROP.J1 | micro-d | 21 | 14 | 7 | 0 | ok |
| ANT_Z.J1 | sma | 1 | 1 | 0 | 0 | ok |
| ANT_N.J1 | sma | 1 | 1 | 0 | 0 | ok |
| ANT_U.J1 | mmcx | 1 | 1 | 0 | 0 | ok |
| BAT.J1 | micro-d | 9 | 4 | 5 | 0 | ok |
| PDM.J1 | micro-d | 37 | 26 | 11 | 9 | ok |
| PDM.J2 | micro-d | 15 | 12 | 3 | 0 | ok |
| OBC.J1 | micro-d | 9 | 4 | 5 | 1 | ok |
| OBC.J2 | micro-d | 21 | 14 | 7 | 0 | ok |
| TTC.J1 | micro-d | 9 | 8 | 1 | 1 | ok |
| TTC.J2 | sma | 1 | 1 | 0 | 0 | ok |
| TTC.J3 | sma | 1 | 1 | 0 | 0 | ok |
| TTC.J4 | mmcx | 1 | 1 | 0 | 0 | ok |
| ADCS.J1 | micro-d | 15 | 8 | 7 | 3 | ok |
| ADCS.J2 | micro-d | 15 | 12 | 3 | 0 | ok |
| GPS.J1 | micro-d | 15 | 10 | 5 | 0 | ok |
| WING_PY.J1 | micro-d | 9 | 4 | 5 | 0 | ok |
| WING_MY.J1 | micro-d | 9 | 4 | 5 | 0 | ok |

## Pin allocation

| Connector | Pin | Net | Role |
|---|---|---|---|
| PL.J1 | 1 | PWR_fpa_cooler | supply |
| PL.J1 | 4 | PWR_payload | return |
| PL.J1 | 6 | PWR_payload | supply |
| PL.J1 | 7 | - | keep-out (6.11.3a) |
| PL.J1 | 8 | PWR_fpa_cooler | return |
| PL.J2 | 1 | CAN_A | H_out |
| PL.J2 | 2 | CAN_A | L_out |
| PL.J2 | 3 | CAN_B | H_out |
| PL.J2 | 4 | CAN_B | L_out |
| PL.J2 | 5 | PL_CMD | A |
| PL.J2 | 6 | PL_TLM | A |
| PL.J2 | 7 | PL_TLM | B |
| PL.J2 | 9 | PL_CMD | B |
| ST1.J1 | 1 | PWR5_ST1 | supply |
| ST1.J1 | 2 | ST1_LINK | A |
| ST1.J1 | 3 | ST1_LINK | B |
| ST1.J1 | 8 | PWR5_ST1 | return |
| ST2.J1 | 1 | PWR5_ST2 | supply |
| ST2.J1 | 2 | ST2_LINK | A |
| ST2.J1 | 3 | ST2_LINK | B |
| ST2.J1 | 8 | PWR5_ST2 | return |
| PROP.J1 | 1 | PWR_prop | supply |
| PROP.J1 | 2 | PWR_prop | supply |
| PROP.J1 | 3 | PWR_prop | supply |
| PROP.J1 | 4 | CAN_A | H_in |
| PROP.J1 | 5 | CAN_A | L_in |
| PROP.J1 | 6 | CAN_A | H_out |
| PROP.J1 | 7 | CAN_A | L_out |
| PROP.J1 | 8 | CAN_B | H_in |
| PROP.J1 | 9 | CAN_B | L_in |
| PROP.J1 | 10 | CAN_B | H_out |
| PROP.J1 | 11 | CAN_B | L_out |
| PROP.J1 | 16 | PWR_prop | return |
| PROP.J1 | 17 | PWR_prop | return |
| PROP.J1 | 18 | PWR_prop | return |
| ANT_Z.J1 | 1 | RF_sband_patch_zenith | core |
| ANT_N.J1 | 1 | RF_sband_patch_nadir | core |
| ANT_U.J1 | 1 | RF_uhf_dipole | core |
| BAT.J1 | 1 | PWR_htr_bat | supply |
| BAT.J1 | 2 | BAT_TEMP | sig |
| BAT.J1 | 3 | BAT_TEMP | rtn |
| BAT.J1 | 8 | PWR_htr_bat | return |
| PDM.J1 | 1 | PWR_prop | supply |
| PDM.J1 | 2 | PWR_prop | supply |
| PDM.J1 | 3 | PWR_prop | supply |
| PDM.J1 | 4 | PWR_htr_bat | supply |
| PDM.J1 | 5 | - | keep-out (6.11.3a) |
| PDM.J1 | 6 | PWR_aocs_wheels | return |
| PDM.J1 | 7 | PWR_fpa_cooler | return |
| PDM.J1 | 8 | - | keep-out (6.11.3a) |
| PDM.J1 | 9 | PWR_payload | supply |
| PDM.J1 | 10 | BW_PY | cmd |
| PDM.J1 | 11 | - | keep-out (6.11.3a) |
| PDM.J1 | 12 | PWR_payload | return |
| PDM.J1 | 13 | PWR_htr_obc | return |
| PDM.J1 | 14 | - | keep-out (6.11.3a) |
| PDM.J1 | 15 | BW_MY | cmd |
| PDM.J1 | 16 | - | keep-out (6.11.3a) |
| PDM.J1 | 17 | PWR_ttc_rx | return |
| PDM.J1 | 18 | PWR_ttc_tx | return |
| PDM.J1 | 19 | PWR_obc | return |
| PDM.J1 | 20 | PWR_aocs_wheels | supply |
| PDM.J1 | 21 | PWR_fpa_cooler | supply |
| PDM.J1 | 22 | PWR_ttc_tx | supply |
| PDM.J1 | 23 | - | keep-out (6.11.3a) |
| PDM.J1 | 24 | PWR_prop | return |
| PDM.J1 | 25 | PWR_prop | return |
| PDM.J1 | 26 | PWR_prop | return |
| PDM.J1 | 27 | - | keep-out (6.11.3a) |
| PDM.J1 | 28 | PWR_obc | supply |
| PDM.J1 | 29 | PWR_htr_obc | supply |
| PDM.J1 | 30 | - | keep-out (6.11.3a) |
| PDM.J1 | 31 | BW_PY | rtn |
| PDM.J1 | 32 | - | keep-out (6.11.3a) |
| PDM.J1 | 33 | PWR_ttc_rx | supply |
| PDM.J1 | 36 | BW_MY | rtn |
| PDM.J1 | 37 | PWR_htr_bat | return |
| PDM.J2 | 1 | CAN_A | H_in |
| PDM.J2 | 2 | CAN_A | L_in |
| PDM.J2 | 3 | CAN_A | H_out |
| PDM.J2 | 4 | CAN_A | L_out |
| PDM.J2 | 5 | CAN_B | H_in |
| PDM.J2 | 6 | CAN_B | L_in |
| PDM.J2 | 7 | CAN_B | H_out |
| PDM.J2 | 8 | CAN_B | L_out |
| PDM.J2 | 9 | DEP_PY | sig |
| PDM.J2 | 10 | DEP_PY | rtn |
| PDM.J2 | 11 | DEP_MY | sig |
| PDM.J2 | 12 | DEP_MY | rtn |
| OBC.J1 | 1 | PWR_obc | supply |
| OBC.J1 | 4 | PWR_htr_obc | return |
| OBC.J1 | 6 | PWR_htr_obc | supply |
| OBC.J1 | 7 | - | keep-out (6.11.3a) |
| OBC.J1 | 8 | PWR_obc | return |
| OBC.J2 | 1 | CAN_A | H_in |
| OBC.J2 | 2 | CAN_A | L_in |
| OBC.J2 | 3 | CAN_A | H_out |
| OBC.J2 | 4 | CAN_A | L_out |
| OBC.J2 | 5 | CAN_B | H_in |
| OBC.J2 | 6 | CAN_B | L_in |
| OBC.J2 | 7 | CAN_B | H_out |
| OBC.J2 | 8 | CAN_B | L_out |
| OBC.J2 | 9 | PL_CMD | A |
| OBC.J2 | 10 | PL_CMD | B |
| OBC.J2 | 11 | PL_TLM | A |
| OBC.J2 | 12 | BAT_TEMP | sig |
| OBC.J2 | 13 | BAT_TEMP | rtn |
| OBC.J2 | 21 | PL_TLM | B |
| TTC.J1 | 1 | PWR_ttc_tx | supply |
| TTC.J1 | 2 | CAN_A | H_in |
| TTC.J1 | 3 | CAN_A | L_in |
| TTC.J1 | 4 | PWR_ttc_rx | return |
| TTC.J1 | 5 | CAN_B | H_in |
| TTC.J1 | 6 | PWR_ttc_rx | supply |
| TTC.J1 | 7 | - | keep-out (6.11.3a) |
| TTC.J1 | 8 | PWR_ttc_tx | return |
| TTC.J1 | 9 | CAN_B | L_in |
| TTC.J2 | 1 | RF_sband_patch_zenith | core |
| TTC.J3 | 1 | RF_sband_patch_nadir | core |
| TTC.J4 | 1 | RF_uhf_dipole | core |
| ADCS.J1 | 1 | PWR_aocs_wheels | supply |
| ADCS.J1 | 2 | - | keep-out (6.11.3a) |
| ADCS.J1 | 3 | PWR5_ST2 | return |
| ADCS.J1 | 4 | PWR5_GPS | return |
| ADCS.J1 | 5 | - | keep-out (6.11.3a) |
| ADCS.J1 | 6 | PWR5_GPS | supply |
| ADCS.J1 | 7 | PWR5_ST1 | supply |
| ADCS.J1 | 8 | PWR5_ST2 | supply |
| ADCS.J1 | 11 | PWR_aocs_wheels | return |
| ADCS.J1 | 12 | PWR5_ST1 | return |
| ADCS.J1 | 13 | - | keep-out (6.11.3a) |
| ADCS.J2 | 1 | CAN_A | H_in |
| ADCS.J2 | 2 | CAN_A | L_in |
| ADCS.J2 | 3 | CAN_A | H_out |
| ADCS.J2 | 4 | CAN_A | L_out |
| ADCS.J2 | 5 | CAN_B | H_in |
| ADCS.J2 | 6 | CAN_B | L_in |
| ADCS.J2 | 7 | CAN_B | H_out |
| ADCS.J2 | 8 | CAN_B | L_out |
| ADCS.J2 | 9 | ST1_LINK | A |
| ADCS.J2 | 10 | ST1_LINK | B |
| ADCS.J2 | 11 | ST2_LINK | A |
| ADCS.J2 | 12 | ST2_LINK | B |
| GPS.J1 | 1 | PWR5_GPS | supply |
| GPS.J1 | 2 | CAN_A | H_in |
| GPS.J1 | 3 | CAN_A | L_in |
| GPS.J1 | 4 | CAN_A | H_out |
| GPS.J1 | 5 | CAN_A | L_out |
| GPS.J1 | 6 | CAN_B | H_in |
| GPS.J1 | 7 | CAN_B | L_in |
| GPS.J1 | 8 | CAN_B | H_out |
| GPS.J1 | 11 | PWR5_GPS | return |
| GPS.J1 | 15 | CAN_B | L_out |
| WING_PY.J1 | 1 | BW_PY | cmd |
| WING_PY.J1 | 2 | DEP_PY | sig |
| WING_PY.J1 | 3 | DEP_PY | rtn |
| WING_PY.J1 | 8 | BW_PY | rtn |
| WING_MY.J1 | 1 | BW_MY | cmd |
| WING_MY.J1 | 2 | DEP_MY | sig |
| WING_MY.J1 | 3 | DEP_MY | rtn |
| WING_MY.J1 | 8 | BW_MY | rtn |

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

## Gauge, drop, loss and derating per net

| Net | AWG | Set by | Length (m) | Current per wire (A) | Derated (A) | Bundle N | Drop (mV) | Allocation (mV) | Loss (mW) | Loss (dB) | Trip (A) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| PWR_obc | 24 | max_awg | 0.252 | 0.250 | 1.53 | 29 | 12.3 | 240 | 3.07 | - | 2 |
| PWR_ttc_rx | 24 | max_awg | 0.286 | 0.062 | 1.53 | 29 | 3.5 | 240 | 0.22 | - | 0.3 |
| PWR_ttc_tx | 24 | max_awg | 0.286 | 0.404 | 1.53 | 29 | 22.5 | 240 | 9.12 | - | 1 |
| PWR_payload | 24 | max_awg | 0.283 | 0.194 | 1.53 | 25 | 10.7 | 240 | 2.07 | - | 2.5 |
| PWR_fpa_cooler | 24 | max_awg | 0.283 | 0.540 | 1.53 | 25 | 29.7 | 240 | 16.03 | - | 1 |
| PWR_htr_bat | 24 | max_awg | 0.252 | 0.328 | 1.53 | 25 | 16.1 | 240 | 5.28 | - | 0.5 |
| PWR_htr_obc | 24 | max_awg | 0.252 | 0.164 | 1.53 | 29 | 8.0 | 240 | 1.32 | - | 0.3 |
| PWR_aocs_wheels | 24 | max_awg | 0.206 | 0.566 | 2.95 | 2 | 22.7 | 240 | 12.86 | - | 0.8 |
| PWR_prop | 24 | max_awg | 0.286 | 1.047 | 1.64 | 14 | 58.4 | 240 | 183.42 | - | 4 |
| RF_sband_patch_zenith | coax | coax | 0.251 | 0.000 | - | 1 | - | - | 0.00 | 0.45 | - |
| RF_sband_patch_nadir | coax | coax | 0.553 | 0.000 | - | 1 | - | - | 0.00 | 0.75 | - |
| RF_uhf_dipole | coax | coax | 0.220 | 0.000 | - | 1 | - | - | 0.00 | 0.42 | - |
| CAN_A | 26 | max_awg | 1.621 | 0.000 | 1.10 | 29 | - | - | 0.00 | - | - |
| CAN_B | 26 | max_awg | 1.621 | 0.000 | 1.10 | 29 | - | - | 0.00 | - | - |
| PL_CMD | 26 | max_awg | 0.351 | 0.000 | 1.10 | 29 | - | - | 0.00 | - | - |
| PL_TLM | 26 | max_awg | 0.351 | 0.000 | 1.10 | 29 | - | - | 0.00 | - | - |
| ST1_LINK | 26 | max_awg | 0.341 | 0.000 | 1.10 | 29 | - | - | 0.00 | - | - |
| ST2_LINK | 26 | max_awg | 0.341 | 0.000 | 1.10 | 29 | - | - | 0.00 | - | - |
| PWR5_ST1 | 24 | max_awg | 0.329 | 0.168 | 1.53 | 29 | 10.8 | 95 | 1.82 | - | - |
| PWR5_ST2 | 24 | max_awg | 0.329 | 0.168 | 1.53 | 29 | 10.8 | 95 | 1.82 | - | - |
| PWR5_GPS | 24 | max_awg | 0.263 | 0.211 | 1.53 | 29 | 10.8 | 95 | 2.27 | - | - |
| BAT_TEMP | 26 | max_awg | 0.297 | 0.000 | 1.10 | 29 | - | - | 0.00 | - | - |
| BW_PY | 24 | max_awg | 0.415 | 1.000 | 1.53 | 25 | 80.9 | 240 | 80.94 | - | - |
| BW_MY | 24 | max_awg | 0.415 | 1.000 | 1.53 | 25 | 80.9 | 240 | 80.94 | - | - |
| DEP_PY | 26 | max_awg | 0.427 | 0.000 | 1.10 | 25 | - | - | 0.00 | - | - |
| DEP_MY | 26 | max_awg | 0.427 | 0.000 | 1.10 | 25 | - | - | 0.00 | - | - |

## Mass roll-up

| Item | kg |
|---|---|
| conductor_kg | 0.0312 |
| insulation_kg | 0.0098 |
| coax_kg | 0.0123 |
| shield_kg | 0.0185 |
| connectors_kg | 0.0718 |
| ties_sleeving_kg | 0.0144 |
| total_kg | 0.1580 |

## Bundle count per trunk edge

| Trunk edge | Conductors |
|---|---|
| T0-T1 | 21 |
| T0-TN | 1 |
| T1-T2 | 25 |
| T2-T3 | 29 |
| T2-TP | 14 |
| T3-T4 | 17 |
| T4-T5 | 10 |
| T5-T6 | 1 |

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

## Result

```yaml
totals:
  units: 15
  nets: 26
  conductors: 73
  shields: 19
  connectors: 22
  contacts_used: 146
  contacts_total: 226
  wire_length_m: 21.995908000000004
  worst_drop_fraction_of_allocation: 0.33726622438218345
  max_bundle: 29
mass:
  conductor_kg: 0.031206130327213605
  insulation_kg: 0.00981299368560805
  coax_kg: 0.012289200000000002
  shield_kg: 0.018505344000000007
  connectors_kg: 0.0718
  ties_sleeving_kg: 0.014361366801282166
  total_kg: 0.15797503481410383
  kind: estimated
  basis: conductor mass from the AWG law and copper density (NIST HB100); insulation,
    shields, coax, connectors and ties are engineering estimates (data/parts.yaml)
nets:
  PWR_obc:
    awg: 24
    governs: max_awg
    length_m: 0.25168
    drop_V: 0.012264226341170303
    drop_alloc_V: 0.24
    loss_W: 0.003066056585292576
    derated_A: 1.5275
    worst_wire_A: 0.25
    n_bundle: 29
    trip_A: 2.0
    trip_over_derated: true
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR_ttc_rx:
    awg: 24
    governs: max_awg
    length_m: 0.28600000000000003
    drop_V: 0.0034841552105597455
    drop_alloc_V: 0.24
    loss_W: 0.0002177597006599841
    derated_A: 1.5275
    worst_wire_A: 0.0625
    n_bundle: 29
    trip_A: 0.3
    trip_over_derated: false
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR_ttc_tx:
    awg: 24
    governs: max_awg
    length_m: 0.28600000000000003
    drop_V: 0.022544533715386592
    drop_alloc_V: 0.24
    loss_W: 0.009117274664310754
    derated_A: 1.5275
    worst_wire_A: 0.40441176470588236
    n_bundle: 29
    trip_A: 1.0
    trip_over_derated: false
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR_payload:
    awg: 24
    governs: max_awg
    length_m: 0.28256800000000004
    drop_V: 0.010666422205172766
    drop_alloc_V: 0.24
    loss_W: 0.002065680356635571
    derated_A: 1.5275
    worst_wire_A: 0.19366197183098594
    n_bundle: 25
    trip_A: 2.5
    trip_over_derated: true
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR_fpa_cooler:
    awg: 24
    governs: max_awg
    length_m: 0.28256800000000004
    drop_V: 0.029718089335536938
    drop_alloc_V: 0.24
    loss_W: 0.016034940288958778
    derated_A: 1.5275
    worst_wire_A: 0.539568345323741
    n_bundle: 25
    trip_A: 1.0
    trip_over_derated: false
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR_htr_bat:
    awg: 24
    governs: max_awg
    length_m: 0.25168
    drop_V: 0.016087333935177094
    drop_alloc_V: 0.24
    loss_W: 0.005275553180902982
    derated_A: 1.5275
    worst_wire_A: 0.32793209876543206
    n_bundle: 25
    trip_A: 0.5
    trip_over_derated: false
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR_htr_obc:
    awg: 24
    governs: max_awg
    length_m: 0.25168
    drop_V: 0.008043666967588547
    drop_alloc_V: 0.24
    loss_W: 0.0013188882952257456
    derated_A: 1.5275
    worst_wire_A: 0.16396604938271603
    n_bundle: 29
    trip_A: 0.3
    trip_over_derated: false
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR_aocs_wheels:
    awg: 24
    governs: max_awg
    length_m: 0.20592000000000002
    drop_V: 0.022719321523951848
    drop_alloc_V: 0.24
    loss_W: 0.012859993315444442
    derated_A: 2.9458928571428573
    worst_wire_A: 0.5660377358490566
    n_bundle: 2
    trip_A: 0.8
    trip_over_derated: false
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR_prop:
    awg: 24
    governs: max_awg
    length_m: 0.28600000000000003
    drop_V: 0.05838073609520288
    drop_alloc_V: 0.24
    loss_W: 0.18341840459029254
    derated_A: 1.636607142857143
    worst_wire_A: 1.0472541507024264
    n_bundle: 14
    trip_A: 4.0
    trip_over_derated: false
    loss_db: null
    capacitance_F: {}
    notes: []
  RF_sband_patch_zenith:
    awg: null
    governs: coax
    length_m: 0.2508
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: null
    worst_wire_A: 0.0
    n_bundle: 1
    trip_A: null
    trip_over_derated: null
    loss_db: 0.45080000000000003
    capacitance_F: {}
    notes: []
  RF_sband_patch_nadir:
    awg: null
    governs: coax
    length_m: 0.5533000000000001
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: null
    worst_wire_A: 0.0
    n_bundle: 1
    trip_A: null
    trip_over_derated: null
    loss_db: 0.7533000000000001
    capacitance_F: {}
    notes: []
  RF_uhf_dipole:
    awg: null
    governs: coax
    length_m: 0.22000000000000003
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: null
    worst_wire_A: 0.0
    n_bundle: 1
    trip_A: null
    trip_over_derated: null
    loss_db: 0.42000000000000004
    capacitance_F: {}
    notes: []
  CAN_A:
    awg: 26
    governs: max_awg
    length_m: 1.6210480000000003
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes:
    - 7 nodes daisy-chained, total bus length 1.62 m, 120 ohm termination at both
      ends
  CAN_B:
    awg: 26
    governs: max_awg
    length_m: 1.6210480000000003
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes:
    - 7 nodes daisy-chained, total bus length 1.62 m, 120 ohm termination at both
      ends
  PL_CMD:
    awg: 26
    governs: max_awg
    length_m: 0.3512080000000001
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  PL_TLM:
    awg: 26
    governs: max_awg
    length_m: 0.3512080000000001
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  ST1_LINK:
    awg: 26
    governs: max_awg
    length_m: 0.34091200000000005
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  ST2_LINK:
    awg: 26
    governs: max_awg
    length_m: 0.34091200000000005
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR5_ST1:
    awg: 24
    governs: max_awg
    length_m: 0.3294720000000001
    drop_V: 0.01081599138375364
    drop_alloc_V: 0.095
    loss_W: 0.0018216406541058763
    derated_A: 1.5275
    worst_wire_A: 0.16842105263157894
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR5_ST2:
    awg: 24
    governs: max_awg
    length_m: 0.3294720000000001
    drop_V: 0.01081599138375364
    drop_alloc_V: 0.095
    loss_W: 0.0018216406541058763
    derated_A: 1.5275
    worst_wire_A: 0.16842105263157894
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  PWR5_GPS:
    awg: 24
    governs: max_awg
    length_m: 0.2631200000000001
    drop_V: 0.010797213620934625
    drop_alloc_V: 0.095
    loss_W: 0.002273097604407289
    derated_A: 1.5275
    worst_wire_A: 0.21052631578947367
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  BAT_TEMP:
    awg: 26
    governs: max_awg
    length_m: 0.29744000000000004
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 29
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F:
      core-core: 2.974400000000001e-11
    notes: []
  BW_PY:
    awg: 24
    governs: max_awg
    length_m: 0.41527200000000014
    drop_V: 0.08094389385172403
    drop_alloc_V: 0.24
    loss_W: 0.08094389385172403
    derated_A: 1.5275
    worst_wire_A: 1.0
    n_bundle: 25
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  BW_MY:
    awg: 24
    governs: max_awg
    length_m: 0.41527200000000014
    drop_V: 0.08094389385172403
    drop_alloc_V: 0.24
    loss_W: 0.08094389385172403
    derated_A: 1.5275
    worst_wire_A: 1.0
    n_bundle: 25
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F: {}
    notes: []
  DEP_PY:
    awg: 26
    governs: max_awg
    length_m: 0.4267120000000001
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 25
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F:
      core-core: 4.2671200000000014e-11
    notes: []
  DEP_MY:
    awg: 26
    governs: max_awg
    length_m: 0.4267120000000001
    drop_V: null
    drop_alloc_V: null
    loss_W: 0.0
    derated_A: 1.105
    worst_wire_A: 0.0
    n_bundle: 25
    trip_A: null
    trip_over_derated: null
    loss_db: null
    capacitance_F:
      core-core: 4.2671200000000014e-11
    notes: []
connectors:
  PL.J1:
    family: micro-d
    contacts: 9
    used: 4
    spare: 5
    keepout:
    - 7
  PL.J2:
    family: micro-d
    contacts: 9
    used: 8
    spare: 1
    keepout: []
  ST1.J1:
    family: micro-d
    contacts: 9
    used: 4
    spare: 5
    keepout: []
  ST2.J1:
    family: micro-d
    contacts: 9
    used: 4
    spare: 5
    keepout: []
  PROP.J1:
    family: micro-d
    contacts: 21
    used: 14
    spare: 7
    keepout: []
  ANT_Z.J1:
    family: sma
    contacts: 1
    used: 1
    spare: 0
    keepout: []
  ANT_N.J1:
    family: sma
    contacts: 1
    used: 1
    spare: 0
    keepout: []
  ANT_U.J1:
    family: mmcx
    contacts: 1
    used: 1
    spare: 0
    keepout: []
  BAT.J1:
    family: micro-d
    contacts: 9
    used: 4
    spare: 5
    keepout: []
  PDM.J1:
    family: micro-d
    contacts: 37
    used: 26
    spare: 11
    keepout:
    - 5
    - 8
    - 11
    - 14
    - 16
    - 23
    - 27
    - 30
    - 32
  PDM.J2:
    family: micro-d
    contacts: 15
    used: 12
    spare: 3
    keepout: []
  OBC.J1:
    family: micro-d
    contacts: 9
    used: 4
    spare: 5
    keepout:
    - 7
  OBC.J2:
    family: micro-d
    contacts: 21
    used: 14
    spare: 7
    keepout: []
  TTC.J1:
    family: micro-d
    contacts: 9
    used: 8
    spare: 1
    keepout:
    - 7
  TTC.J2:
    family: sma
    contacts: 1
    used: 1
    spare: 0
    keepout: []
  TTC.J3:
    family: sma
    contacts: 1
    used: 1
    spare: 0
    keepout: []
  TTC.J4:
    family: mmcx
    contacts: 1
    used: 1
    spare: 0
    keepout: []
  ADCS.J1:
    family: micro-d
    contacts: 15
    used: 8
    spare: 7
    keepout:
    - 2
    - 5
    - 13
  ADCS.J2:
    family: micro-d
    contacts: 15
    used: 12
    spare: 3
    keepout: []
  GPS.J1:
    family: micro-d
    contacts: 15
    used: 10
    spare: 5
    keepout: []
  WING_PY.J1:
    family: micro-d
    contacts: 9
    used: 4
    spare: 5
    keepout: []
  WING_MY.J1:
    family: micro-d
    contacts: 9
    used: 4
    spare: 5
    keepout: []
ait_counts:
  continuity: 92
  dwv: 92
  ir: 92
  bond: 16
  isolation: 15
dwv_V: 707.0
dwv_form: dc
rules:
  standard: msfc
  wire_rating_c: 150.0
  harness_temp_c: 60.0
  contact_standard: ecss
provenance:
  PL.position: geometry.yaml:payload.position_m
  ST1.position: geometry.yaml:star_trackers[0].position_m
  ST2.position: geometry.yaml:star_trackers[1].position_m
  PROP.position: geometry.yaml:thrusters[0].position_m
  ANT_Z.position: geometry.yaml:antennas[1].position_m
  ANT_N.position: geometry.yaml:antennas[0].position_m
  ANT_U.position: geometry.yaml:antennas[2].position_m
  BAT.position: '[EXTENSION H-01]'
  PDM.position: '[EXTENSION H-01]'
  OBC.position: '[EXTENSION H-01]'
  TTC.position: '[EXTENSION H-01]'
  ADCS.position: '[EXTENSION H-01]'
  GPS.position: '[EXTENSION H-01]'
  WING_PY.position: '[EXTENSION H-01] wing root at the face centre (books/S8 assumption)'
  WING_MY.position: '[EXTENSION H-01] wing root at the face centre (books/S8 assumption)'
```

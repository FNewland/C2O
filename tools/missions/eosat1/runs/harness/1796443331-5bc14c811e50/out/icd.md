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

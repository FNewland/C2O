# SIL: COM-001 EPS checkout steps 1, 2, 7 and the P1 PUS services with the external OBSW

## steps (proxy)

| Step | S1 | Telemetry checks | Events | TM[1,1] after (s) | Result |
|---|---|---|---|---|---|
| COM-001 step 1: HK_REQUEST(sid=1) | [1, 3, 7] | eps.bus_voltage >= 28.4: ok (32.65), eps.bus_voltage <= 34: ok (32.65) |  | 0.0006 | pass |
| COM-001 step 2: GET_PARAM(param_id=0x0100) | [1, 3, 7] |  |  | 0.0003 | pass |
| COM-001 step 2: GET_PARAM(param_id=0x0101) | [1, 3, 7] | eps.bat_voltage >= 24: ok (32.66), eps.bat_voltage <= 33.6: ok (32.66), eps.bat_soc > 70: ok (90.04) |  | 0.0003 | pass |
| COM-001 step 7: EPS_POWER_ON(line_index=5) | [1, 3, 7] | eps.bus_voltage >= 28.4: ok (32.65), eps.bus_voltage <= 34: ok (32.65) |  | 0.208 | pass |
| COM-001 step 7: EPS_POWER_OFF(line_index=5) | [1, 3, 7] | eps.bus_voltage >= 28.8: ok (32.69), eps.bus_voltage <= 34: ok (32.69) | 0x0110 | 0.9591 | pass |
| S17 connection test | [1, 3, 7] |  |  | 0.0003 | pass |
| S3 one-shot EPS HK (owned SID 1) | [1, 3, 7] | eps.bus_voltage >= 24: ok (32.66) |  | 0.0003 | pass |
| S3 interval change on SID 1 | [1, 3, 7] |  |  | 0.0002 | pass |
| S3 interval out of range is refused at execution | [1, 3, 8] |  |  | 0.0002 | pass |
| S20 report a measured EPS parameter | [1, 3, 7] |  | 0x030B | 0.0002 | pass |
| S20 set the battery heater setpoint (settable) | [1, 3, 7] | eps.battery_heater_setpoint == 4: ok (4.0) |  | 0.0002 | pass |
| S20 set a measured parameter is refused | [1, 3, 8] |  | 0x030B | 0.0003 | pass |
| S5 disable BATTERY_SOC_CRITICAL (owned event) | [1, 3, 7] |  |  | 0.0002 | pass |
| Power on the OBC heater (forwarded to the simulator's model) | [1, 3, 7] | eps.pl_htr_obc == 1: ok (1.0) | 0x0110 | 0.9628 | pass |
| FDIR: SoC 8 % -> BATTERY_SOC_WARNING, OBSW sheds the heater (completed by the model); CRITICAL (disabled) not reported |  |  | 0x0054, 0x0100, 0x0101, 0x0103, 0x0104, 0x0106, 0x0111, 0x0506, 0x0507, 0x0F00, 0x0F01, 0x0F05, 0x0F07, 0x0F08, 0x8101, 0x8105, 0x9101, 0x9105 |  | pass |
| Restore SoC |  |  | 0x0054, 0x0F06, 0xA000, 0xA001, 0xA002, 0xA003 |  | pass |
| S5 enable BATTERY_SOC_CRITICAL again | [1, 3, 7] |  |  | 0.0007 | pass |
| A TC with a corrupted CRC is refused at acceptance | [2] |  | 0x030B |  | pass |

## Checks

- **pass** COM-001 step 1: HK_REQUEST(sid=1): 
- **pass** COM-001 step 2: GET_PARAM(param_id=0x0100): 
- **pass** COM-001 step 2: GET_PARAM(param_id=0x0101): 
- **pass** COM-001 step 7: EPS_POWER_ON(line_index=5): 
- **pass** COM-001 step 7: EPS_POWER_OFF(line_index=5): 
- **pass** S17 connection test: 
- **pass** S3 one-shot EPS HK (owned SID 1): 
- **pass** S3 interval change on SID 1: 
- **pass** S3 interval out of range is refused at execution: {'subtype': 8, 'request_id': 16393, 'apid': 1, 'seq': 9, 'code': 3, 'reason': 'HK interval 5000 s outside (0, 3600] s'}
- **pass** S20 report a measured EPS parameter: 
- **pass** S20 set the battery heater setpoint (settable): 
- **pass** S20 set a measured parameter is refused: {'subtype': 8, 'request_id': 16396, 'apid': 1, 'seq': 12, 'code': 7, 'reason': 'parameter 0x0101 eps.bat_soc is a measured value and cannot be set'}
- **pass** S5 disable BATTERY_SOC_CRITICAL (owned event): 
- **pass** Power on the OBC heater (forwarded to the simulator's model): 
- **pass** FDIR: SoC 8 % -> BATTERY_SOC_WARNING, OBSW sheds the heater (completed by the model); CRITICAL (disabled) not reported: 
- **pass** Restore SoC: 
- **pass** S5 enable BATTERY_SOC_CRITICAL again: 
- **pass** A TC with a corrupted CRC is refused at acceptance: {'subtype': 2, 'request_id': 17392, 'apid': 1, 'seq': 1008, 'code': 3, 'reason': 'TC packet error control (CRC) mismatch'}
- **pass** failed steps: 0 <= 0

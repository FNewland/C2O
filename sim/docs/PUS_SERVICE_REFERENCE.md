# PUS Service Reference — EOSAT-1 Spacecraft Simulator {#pus-service-reference--eosat-1-spacecraft-simulator}

**ECSS-E-ST-70-41C Standard Compliance**

This document provides a complete reference for all PUS (Packet Utilization Standard) services implemented in the EOSAT-1 simulator. Use this guide to understand how to command the spacecraft and interpret telemetry responses.

---

## Table of Contents {#table-of-contents}

1. [Service Overview](#service-overview)
2. [Service 1: Request Verification](#service-1-request-verification)
3. [Service 2: Device Access](#service-2-device-access)
4. [Service 3: Housekeeping](#service-3-housekeeping)
5. [Service 5: Event Reporting](#service-5-event-reporting)
6. [Service 6: Memory Management](#service-6-memory-management)
7. [Service 8: Function Management](#service-8-function-management)
8. [Service 9: Time Management](#service-9-time-management)
9. [Service 11: Activity Scheduling](#service-11-activity-scheduling)
10. [Service 12: On-Board Monitoring](#service-12-on-board-monitoring)
11. [Service 13: Large Data Transfer](#service-13-large-data-transfer)
12. [Service 15: TM Storage](#service-15-tm-storage)
13. [Service 17: Connection Test](#service-17-connection-test)
14. [Service 18: On-Board Control Procedures](#service-18-on-board-control-procedures)
15. [Service 19: Event-Action](#service-19-event-action)
16. [Service 20: Parameter Management](#service-20-parameter-management)

---

## Service Overview {#service-overview}

| Service | Subtypes implemented (TC → TM) | Purpose | Subsystems |
|---------|-------------------------------|---------|-----------|
| S1 | (TM only) 1, 2, 3, 4, 5, 6, 7, 8 | Command acceptance & execution reports | All |
| S2 | 1, 8 → 9 | Low-level device on/off + status report | EPS, AOCS, TCS, TTC, OBDH, Payload |
| S3 | 1, 3, 5, 6, 27, 31 → 25 | Periodic telemetry data collection | All |
| S5 | 5, 6, 128\*, 129\* → 1, 2, 3, 4 | Autonomous event generation | All |
| S6 | 2, 5, 9 → 6, 10 | Onboard memory dump/load/check | OBDH |
| S8 | 1 (func_id 0–98, 100–120) → — | Direct function/command execution | All |
| S9 | 128\*, 129\* → 2 | Spacecraft time sync & correlation | OBDH, TTC |
| S11 | 1, 2, 3, 4, 5, 16 → 10, 128\* | Telecommand scheduling with timing | OBDH |
| S12 | 1, 2, 5, 6, 8, 15, 16 → 9, 12 | Parameter threshold monitoring | All |
| S13 | 128\*, 130\*, 132\*, 133\* → 129\*, 131\*, 134\* | Block-based data downlink (images) | Payload |
| S15 | 1, 2, 11, 12, 128\* → 13 | Telemetry storage management | OBDH |
| S17 | 1 → 2 | Connection test, link validation | TTC |
| S18 | 1, 2, 3, 4, 8 → 9 | On-board control procedures (OBCP) | OBDH |
| S19 | 1, 2, 4, 5, 10 → 11 | Autonomous event-triggered response | All |
| S20 | 1 (report), 3 (set) → 2 (report) | Parameter set / on-demand read | All subsystems |

Every service and subtype follows ECSS-E-ST-70-41C (15 April 2016) exactly
since the 2026-11 renumbering (`docs/CHANGES_2026-11_BOOK2_BASELINE.md` has the
old-to-new table). Subtypes marked \* are **mission-specific**: they are in the
range the standard leaves to missions (≥ 128) and cover capabilities the
standard does not define — setting the on-board time (TC[9,128]), a one-shot
time report request (TC[9,129]), the ground-driven image download (S13), a
whole-store dump (TC[15,128]), the schedule insert acknowledgement
(TM[11,128]) and enable-all / disable-all event reporting (TC[5,128] /
TC[5,129]). EOSAT-1's wire formats are its own simplified ones (one identifier
per request); the message *types* are the standard's.

S3.1 / S3.3 create and delete a custom SID.

The authoritative list is `SimulationEngine._check_tc_acceptance()` (which
refuses any other service or subtype at acceptance with TM[1,2], failure code
0x0001 or 0x0002) and `ServiceDispatcher.dispatch()` in
`packages/smo-simulator/src/smo_simulator/service_dispatch.py`.

---

## Service 1: Request Verification {#service-1-request-verification}

**Purpose:** Provide command acceptance, execution status, and completion reports.

**Subtypes:**

| Subtype | Direction | Description |
|---------|-----------|-------------|
| TC 1 | TC → — | Report request (request acceptance report) |
| TC 2 | TC → — | Report request (request execution failure report) |
| TM 1 | — → TM | Acceptance report (command accepted by onboard) |
| TM 2 | — → TM | Acceptance failure (command rejected) |
| TM 3 | — → TM | Execution start report |
| TM 4 | — → TM | Execution start failure (command execution failed) |
| TM 5 | — → TM | Execution progress (step N of M) |
| TM 7 | — → TM | Execution completion (command finished) |

**Lifecycle Example:**

```
Ground sends S8 command (SET_AOCS_MODE)
  ↓
Spacecraft S1.1: Acceptance report (request_id=1234)
  ↓
Spacecraft S1.3: Execution start (request_id=1234)
  ↓
Spacecraft S1.5: Progress (request_id=1234, step=1/3)
  ↓
Spacecraft S1.5: Progress (request_id=1234, step=2/3)
  ↓
Spacecraft S1.5: Progress (request_id=1234, step=3/3)
  ↓
Spacecraft S1.7: Execution complete (request_id=1234, result=OK)
```

**Error Handling:**

If command is rejected at acceptance:
```
Ground sends invalid S8 command
  ↓
Spacecraft S1.2: Acceptance failure (request_id=1234, error_code=0x0001)
```

If command starts but fails during execution:
```
Spacecraft S1.3: Execution start (request_id=1234)
  ↓
[Error occurs during execution]
  ↓
Spacecraft S1.4: Execution failure (request_id=1234, error_code=0x0005)
```

### Failure reports and the failure notice (defect #87) {#failure-reports-and-the-failure-notice-defect-87}

ECSS-E-ST-70-41 allows an S1 failure report to carry a **failure notice** data
field after the failure code. EOSAT-1 uses that slot for the human-readable
reason the on-board software produced when it refused the command. Before this
existed, `ttc_basic._tier_permission_error` wrote an excellent reason ("TM rate
is forced to the beacon tier in beacon mode (LOW refused)"), the dispatcher
stored it, and the S1.8 packed only the code — so the operator saw a bare
`1,8` with a number and no way to tell which of the several gates sharing code
`0x0007` had fired.

**Wire format.** The notice is `reason_len(uint8) + reason(UTF-8)`, appended
**strictly after** the historical fields. It is omitted entirely when there is
no reason, and truncated to **160 octets** (never mid-character) when longer.

| Report | Wire format |
|--------|-------------|
| TM 1,1 / 1,7 | `request_id(u32)` |
| TM 1,2 acceptance failure | `request_id(u32) + error_code(u16) [+ reason_len(u8) + reason]` |
| TM 1,4 execution-start failure | `request_id(u16) + error_code(u16) [+ reason_len(u8) + reason]` |
| TM 1,8 execution failure | `request_id(u32) + error_code(u16) [+ reason_len(u8) + reason]` |
| TM 1,3 | `request_id(u16)` |
| TM 1,5 | `request_id(u16) + step(u8)` |

1,4 keeps a **16-bit** request id because that is what
`ServiceDispatcher.generate_s1_exec_fail` has always emitted; 1,2 and 1,8 keep
the 32-bit `((apid & 0x7FF) << 14) | (seq & 0x3FFF)` form built by
`TMBuilder`. Both layouts are decoded by
`smo_common.protocol.pus_services.VerificationData.parse`.

**Backward compatibility.** Because the notice is appended after the fixed
fields, a parser that reads only `>IH` (1,2 / 1,8) or `>HH` (1,4) is
unaffected and keeps working against a spacecraft that sends one. Equally, a
ground segment that reads the notice handles a spacecraft that sends none —
the field simply decodes as absent (empty string).

**Failure codes.** The vocabulary is
`smo_common.protocol.pus_services.FAILURE_CODES`, shared by the on-board
dispatcher and the MCS so the two cannot drift:

| Code | Meaning |
|------|---------|
| `0x0001` | Generic failure / unknown service |
| `0x0002` | Unknown subtype |
| `0x0003` | Invalid parameter or data length |
| `0x0004` | Subsystem unpowered or unreachable |
| `0x0005` | Invalid in the current mode |
| `0x0006` | Not permitted in bootloader |
| `0x0007` | Not permitted in the current state |

Service 6 reuses the low codes with memory-specific meanings
(`MEMORY_FAILURE_CODES`: illegal address, write protected, bad argument,
length exceeded) — see [Service 6](#service-6-memory-management).

The code alone is deliberately not sufficient: several distinct gates share
`0x0007`, which is exactly why the notice exists. **Read the notice, not the
number.**

**Event.** Every refusal — at acceptance *or* at execution — also raises
S5 event `0x030B COMMAND_REJECTED` (severity MEDIUM), whose auxiliary text
carries the command identity (`S8.1 func 65`), the failure code and the same
reason. It therefore appears in the event log, the on-board alarm store and
the MCS FDIR journal, not only against the one verification row the operator
may not be watching. `TC(5,6)` with event type 2 suppresses it if a training
scenario needs the noise gone.

---

## Service 2: Device Access {#service-2-device-access}

**Purpose:** Switch individual on-board devices on and off below the level of
the subsystem function commands (Service 8), and read back their state. This is
what an operator uses to unpower a specific unit — an S12 monitor whose source
device is off is suppressed rather than raising a spurious limit alarm.

**Subtypes:**

| Subtype | Direction | Meaning | Wire format |
|---------|-----------|---------|-------------|
| 1 | TC | Distribute on/off device commands | `device_id (uint16) + state (uint8)` |
| 8 | TC | Acquire data from a physical device (on/off status) → TM(2,9) | `device_id (uint16)` |
| 9 | TM | Physical device data report | `device_id (uint16) + state (uint8)` |

**Device ID ranges** (`ServiceDispatcher._set_device_state`): 0x0100–0x010F EPS,
0x0200–0x021F AOCS, 0x0300–0x030F TCS, 0x0400–0x040F TT&C, 0x0500–0x050F OBDH,
0x0600–0x060F Payload. The catalogue's `S2_*` entries name the shipped devices.

Register load / dump (TC[2,2] / TC[2,5]) is not implemented and is refused at
acceptance. Before the 2026-11 renumbering the status request was TC[2,6] and
an uncatalogued "on/off with verification" TC[2,5] existed; in the standard
those numbers belong to register dumps.

---

## Service 3: Housekeeping {#service-3-housekeeping}

**Purpose:** Request or receive periodic telemetry data (HK reports).

**Structures:**

| SID | Name | Interval | Parameters | Subsystem |
|-----|------|----------|------------|-----------|
| 1 | HK_EPS | 1 s | Battery, solar, bus, power | EPS |
| 2 | HK_AOCS | 4 s | Attitude, rates, wheels, sensors | AOCS |
| 3 | HK_TCS | 60 s | Temperature per zone | TCS |
| 4 | HK_OBDH | 8 s | OBC mode, memory, CPU, CAN | OBDH |
| 5 | HK_Payload | 8 s | FPA temp, storage, compression | Payload |
| 6 | HK_TTC | 8 s | Link margin, PA temp, lock state | TTC |
| 11 | Beacon | 30 s | Condensed spacecraft health beacon — the ONLY HK emitted in bootloader mode (phase ≤ 3), sourced from bootloader APID 0x002 | Bootloader / All |

**Bootloader-mode telemetry contract:** While the OBC is running the bootloader (phases 0–3), only SID 11 is active, emitted from the distinct bootloader APID (0x002 by default). SIDs 1–6 only come online after the application software has booted (phase ≥ 4) and are emitted from the application APID (0x001). Ground operators should expect to see traffic switch from APID 0x002 → 0x001 as the visible sign of successful OBC application boot. An unplanned OBC reboot reverts the spacecraft to bootloader mode automatically and traffic falls back to APID 0x002 / SID 11 only.

**Commands:**

### S3 Subtype 27 — Request One-Shot HK Report {#s3-subtype-27--request-one-shot-hk-report}
```
Parameter: SID (structure ID, uint16)
Example: Request HK_EPS (SID=1)
Response: HK report with 35 parameters (battery SoC, voltage, current, etc.)
```

### S3 Subtype 5 — Enable Periodic HK {#s3-subtype-5--enable-periodic-hk}
```
Parameter: SID (structure ID, uint16)
Default interval: 4 seconds
Response: HK reports sent every 4 s until disabled
```

### S3 Subtype 6 — Disable Periodic HK {#s3-subtype-6--disable-periodic-hk}
```
Parameter: SID (structure ID, uint16)
Response: HK transmission stops (can re-enable with S3.5)
```

### S3 Subtype 31 — Change HK Interval {#s3-subtype-31--change-hk-interval}
```
Parameters: SID (uint16), interval_s (float32)
Example: Change HK_AOCS interval to 2 seconds
Response: HK reports now sent every 2 s
Valid range: 1 — 3600 seconds
```

**HK Parameter Examples:**

**EPS Structure (SID=1):**
```
eps.bat_voltage        [V]      Battery voltage (BPX 8S-1P: 24.0-33.6V, nominal 28.8V)
eps.bat_soc            [%]      Battery state of charge (0-100%)
eps.bat_temp           [C]      Battery temperature (-5 to +50°C)
eps.bus_voltage        [V]      Main bus voltage (follows the battery, capped at 33.4V)
eps.power_gen          [W]      Total solar power generation
eps.power_cons         [W]      Total power consumption
eps.load_shed_stage    [0-3]    Current load shedding stage
eps.power_margin_w     [W]      Generation - consumption
```

**AOCS Structure (SID=2):**
```
aocs.att_q1, q2, q3, q4  [—]    Attitude quaternion (xyzw)
aocs.rate_roll/pitch/yaw [deg/s] Angular velocity
aocs.rw1/2/3/4_speed     [RPM]  Reaction wheel speeds
aocs.mode                 [0-9]  AOCS mode (0=off, 1=safe_boot, etc.)
aocs.total_momentum       [Nms]  System angular momentum
aocs.att_error           [deg]  Pointing error magnitude
```

**TTC Structure (SID=6):**
```
ttc.link_margin        [dB]   Eb/N0 value (link quality)
ttc.pa_temp            [C]    Power amplifier temperature
ttc.carrier_locked     [0/1]  Carrier lock status
ttc.bit_sync_locked    [0/1]  Bit synchronization status
ttc.frame_sync_locked  [0/1]  Frame synchronization status
ttc.ber                [—]    Bit error rate (1e-6 to 1e-4)
```

---

## Service 5: Event Reporting {#service-5-event-reporting}

**Purpose:** Report autonomous spacecraft events (alarms, state changes, sensor anomalies).

**Event Categories:**

| Category | ID Range | Examples | Severity |
|----------|----------|----------|----------|
| Orbital | 0x0001-0x001F | AOS, LOS, Eclipse entry/exit | INFO |
| EPS | 0x0100-0x011F | SoC warning, bus undervoltage, load shed | INFO to HIGH |
| AOCS | 0x0200-0x02FF | Mode change, RW overspeed, ST blind | INFO to HIGH |
| TCS | 0x0400-0x04FF | Temperature alarms, heater stuck | INFO to HIGH |
| TTC | 0x0500-0x05FF | Link margin, PA thermal, lock lost | INFO to HIGH |
| OBDH | 0x0300-0x03FF | Reboot, memory error, bus failure | INFO to HIGH |
| Payload | 0x0600-0x06FF | FPA thermal, storage full, checksum error | INFO to HIGH |
| FDIR | 0x0F00-0x0F0B | Fault detected, recovery started | INFO to HIGH |

**Example Events:**

```
0x0101: BATTERY_SOC_WARNING
  Severity: MEDIUM (yellow alert)
  When: Battery SoC drops below 20%
  Action: Reduce non-critical loads (via S19)

0x0201: RW_OVERSPEED
  Severity: MEDIUM (yellow alert)
  When: Reaction wheel speed exceeds ±5000 RPM
  Action: Disable overspeed wheel or trigger desaturation

0x0401: TCS_OVERTEMP_ALARM
  Severity: HIGH (red alert)
  When: Thermal zone exceeds alarm threshold (e.g., FPA > -3°C)
  Action: Payload off (via S19)

0x0501: CARRIER_LOCK_LOST
  Severity: MEDIUM (yellow alert)
  When: Downlink carrier lock lost
  Action: Increase TX power (via S19)
```

**Commands:**

### S5 Subtype 5 — Enable Event Type {#s5-subtype-5--enable-event-type}
```
Parameter: event_id (uint16)
Example: Enable RW_OVERSPEED (0x0201)
Response: S5 packets will be generated when wheel overspeed detected
```

### S5 Subtype 6 — Disable Event Type {#s5-subtype-6--disable-event-type}
```
Parameter: event_id (uint16)
Example: Disable BATTERY_SOC_WARNING (0x0101)
Response: S5 packets for this event will not be generated
```

### S5 Subtypes 128 / 129 — Enable / Disable All Event Types {#s5-subtypes-128--129--enable--disable-all-event-types}
```
Parameter: none
Mission-specific (ECSS-E-ST-70-41C has no enable-all request; its TC[5,7]
reports the list of disabled events). Not in the command catalogue.
```

**Event Packet Format:**
```
Primary Header (PUS)
Time stamp [8 bytes]: UTC seconds + microseconds
Event ID [2 bytes]: Unique event identifier
Event type [1 byte]: 0=INFO, 1=WARNING, 2=ALARM, 3=CRITICAL
Message [0-256 bytes]: Optional event-specific data
```

---

## Service 6: Memory Management {#service-6-memory-management}

**Purpose:** Load/dump/verify onboard memory (SRAM, EEPROM).

**Commands:**

### S6 Subtype 2 — Load Memory {#s6-subtype-2--load-memory}
```
Parameters:
  memory_id [0=SRAM, 1=EEPROM]
  address [uint32, bytes from start]
  data [variable length]
Example: Load 256 bytes of software patch to EEPROM starting at 0x8000
Response: S1 verification report
Limitations: Simplified implementation, no CRC per block
```

### S6 Subtype 5 — Dump Memory {#s6-subtype-5--dump-memory}
```
Parameters:
  memory_id [0=SRAM, 1=EEPROM]
  address [uint32]
  length [uint16]
Example: Dump 512 bytes from SRAM starting at 0x2000
Response: TM packet with memory contents (may span multiple packets for large dumps)
Limitations: Returns mock data, no real memory model
```

### S6 Subtype 9 — Check Memory CRC {#s6-subtype-9--check-memory-crc}
```
Parameters:
  memory_id [0=SRAM, 1=EEPROM]
  address [uint32]
  length [uint16]
Example: Verify CRC of application firmware (64 KB block)
Response: S1 success with CRC value (hardcoded for now)
Limitations: Simplified, does not reflect real memory state
```

---

## Service 8: Function Management {#service-8-function-management}

**Purpose:** Execute spacecraft functions (commands to each subsystem).

**Structure:**
```
Service: 8
Subtype: 1 (execute function)
Function_ID: 0-255 (command selector)
Data: function-specific parameters
```

**AOCS Functions (func_id 0-15):**

| Func ID | Name | Parameters | Effect |
|---------|------|-----------|--------|
| 0 | AOCS_SET_MODE | mode (0-9) | Set operational mode (safe, detumble, fine point, etc.) |
| 1 | AOCS_DESATURATE | — | Start reaction wheel desaturation sequence |
| 2 | AOCS_DISABLE_WHEEL | wheel_idx (0-3) | Disable specific reaction wheel |
| 3 | AOCS_ENABLE_WHEEL | wheel_idx (0-3) | Enable specific reaction wheel |
| 4 | ST1_POWER | on (0/1) | Power on/off star tracker 1 |
| 5 | ST2_POWER | on (0/1) | Power on/off star tracker 2 |
| 6 | ST_SELECT | unit (1/2) | Select primary star tracker (1=ST1, 2=ST2; 0 is refused) |
| 7 | MAG_SELECT (retired) | — | Removed: a single magnetometer is fitted; refused with 0x0007 |
| 8 | RW_SET_SPEED_BIAS | wheel, bias_rpm | Set reaction wheel speed bias |
| 9 | MTQ_ENABLE | enable (0/1) | Enable/disable magnetorquers |
| 10 | AOCS_SLEW_TO | q_x, q_y, q_z, q_w, rate_dps | Slew to target quaternion |
| 11 | AOCS_CHECK_MOMENTUM | — | Query momentum saturation status |
| 12 | AOCS_BEGIN_ACQUISITION | — | Start automated attitude acquisition |
| 13 | AOCS_GYRO_CALIBRATION | — | Reset gyroscope bias estimate |
| 14 | AOCS_RW_RAMP_DOWN | wheel_idx/255, target_rpm | Gracefully reduce wheel speed |
| 15 | AOCS_SET_DEADBAND | deadband_deg | Set attitude error deadband |

**EPS Functions (func_id 16-25, 81-83):**

| Func ID | Name | Parameters | Effect |
|---------|------|-----------|--------|
| 16 | EPS_PAYLOAD_MODE | mode (0=off, 1=standby, 2=imaging) | Control payload power |
| 17 | EPS_FPA_COOLER | on (0/1) | Enable/disable FPA cooler |
| 18 | EPS_TRANSPONDER_TX | on (0/1) | Enable/disable transponder TX |
| 19 | EPS_POWER_ON | line_index (0-8; 8 = prop) | Switch power line ON |
| 20 | EPS_POWER_OFF | line_index (0-8; 8 = prop) | Switch power line OFF |
| 21 | EPS_RESET_OC_FLAG | line_index (0-8; 8 = prop) | Reset overcurrent trip flag and re-enable line |
| 22 | EPS_SWITCH_LOAD | load_id (0-7), state (0/1) | Switch individual power load on/off |
| 23 | EPS_SET_CHARGE_RATE | rate_a (float, A; 0=auto) | Override battery charge rate |
| 24 | EPS_SOLAR_ARRAY_DRIVE | angle_deg (int16, centi-degrees, -9000..9000) | Set solar array drive angle |
| 25 | EPS_EMERGENCY_LOAD_SHED | stage (0-3) | Immediate load shedding to the given stage |
| 81 | EPS_DEPLOY_WING | wing (0=+Y, 1=-Y, 2=both) | Deploy solar wing (burn wire) |
| 82 | EPS_WING_STATUS | — | Query solar wing deployment status |
| 83 | EPS_SET_MODE | mode (0=nominal, 1=safe, 2=emergency) | Set EPS operating mode |

**Payload Functions (func_id 26-39):**

| Func ID | Name | Parameters | Effect |
|---------|------|-----------|--------|
| 26 | PAYLOAD_SET_MODE | mode (0=off, 1=standby, 2=imaging, 3=calibration) | Set payload operating mode |
| 27 | PAYLOAD_SET_SCENE | scene_id (uint16) | Set scene ID for imaging |
| 28 | PAYLOAD_CAPTURE | scene_id, lines | Trigger image capture |
| 29 | PAYLOAD_DOWNLOAD_IMAGE | scene_id | Queue image for downlink |
| 30 | PAYLOAD_DELETE_IMAGE | scene_id | Delete image from memory |
| 31 | PAYLOAD_MARK_BAD_SEGMENT | segment_id (0-7) | Mark memory segment unusable (num_memory_segments = 8) |
| 32 | PAYLOAD_GET_IMAGE_CATALOG | — | Request stored image catalog |
| 33 | PAYLOAD_SET_BAND_CONFIG | mask (bits 0-3: B/G/R/NIR) | Set spectral band enable mask |
| 34 | PAYLOAD_SET_INTEGRATION_TIME | blue/green/red/nir_ms | Set per-band integration times |
| 35 | PAYLOAD_SET_GAIN | gain (0.1-10.0) | Set detector gain |
| 36 | PAYLOAD_COOLER_SETPOINT | setpoint_C (-20 to 0) | Set FPA cooler target temp |
| 37 | PAYLOAD_START_CALIBRATION | — | Begin calibration sequence |
| 38 | PAYLOAD_STOP_CALIBRATION | — | Abort calibration sequence |
| 39 | PAYLOAD_SET_COMPRESSION | ratio (0=auto, else manual) | Override compression ratio |

**TCS Functions (func_id 40-49):**

| Func ID | Name | Parameters | Effect |
|---------|------|-----------|--------|
| 40 | HEATER_BATTERY | on (0/1) | Battery heater on/off |
| 41 | HEATER_OBC | on (0/1) | OBC heater on/off |
| 42 | HEATER_THRUSTER | on (0/1) | Thruster heater on/off |
| 43 | FPA_COOLER | on (0/1) | FPA cooler on/off |
| 44 | HEATER_SET_SETPOINT | circuit, on_temp, off_temp | Set thermostat setpoints |
| 45 | HEATER_AUTO_MODE | circuit (0-2) | Return heater to auto control |
| 46 | TCS_SET_HEATER_DUTY_LIMIT | circuit, max_duty_pct | Limit heater duty cycle |
| 47 | TCS_DECONTAMINATION_START | target_temp_c | Begin decontamination heating |
| 48 | TCS_DECONTAMINATION_STOP | — | Abort decontamination |
| 49 | TCS_GET_THERMAL_MAP | — | Request thermal status all zones |

**OBDH Functions (func_id 50-62):**

| Func ID | Name | Parameters | Effect |
|---------|------|-----------|--------|
| 50 | OBC_SET_MODE | mode (0=nom, 1=safe, 2=emerg) | Set OBC operating mode |
| 51 | OBC_MEMORY_SCRUB | — | Trigger manual memory scrub |
| 52 | OBC_REBOOT | — | Force OBC reboot (CRITICAL) |
| 53 | OBC_SWITCH_UNIT | — | Switch to redundant OBC (CRITICAL) |
| 54 | OBC_SELECT_BUS | bus (0=A, 1=B) | Select active CAN bus |
| 55 | OBC_BOOT_APP | — | Boot application from bootloader |
| 56 | OBC_BOOT_INHIBIT | inhibit (0/1) | Inhibit/allow auto-boot |
| 57 | OBC_CLEAR_REBOOT_CNT | — | Reset reboot counter |
| 58 | OBC_SET_WATCHDOG_PERIOD | period_ticks (1-1000) | Configure watchdog timeout |
| 59 | OBC_WATCHDOG_ENABLE | — | Enable watchdog monitoring |
| 60 | OBC_WATCHDOG_DISABLE | — | Disable watchdog monitoring |
| 61 | OBC_DIAGNOSTIC | — | Request OBC health diagnostic |
| 62 | OBC_ERROR_LOG | — | Request recent error log |

**TTC Functions (func_id 63-79, 97-98):**

| Func ID | Name | Parameters | Effect |
|---------|------|-----------|--------|
| 63 | TTC_SWITCH_PRIMARY | — | Switch to primary transponder |
| 64 | TTC_SWITCH_REDUNDANT | — | Switch to redundant transponder |
| 65 | TTC_SET_DATA_RATE | rate (uint8 tier code: 0=LOW, 1=HIGH, 255=SAFE) | Select a rung of the TM data-rate ladder — see below |
| 66 | TTC_PA_ON | — | Enable power amplifier |
| 67 | TTC_PA_OFF | — | Disable power amplifier |
| 68 | TTC_SET_TX_POWER | level uint8 (0=LOW 1.0 W, 1=NOMINAL 2.0 W, 2=HIGH 5.0 W) | Select an SSPA operating point. Discrete steps only; an unknown code is rejected with S1.8 error 0x0003, never clamped. The old '2 = 8 W' exceeded pa_max_power_w = 5.0 W and was never executable. |
| 69 | TTC_DEPLOY_ANTENNA | — | Deploy antenna (burn-wire) |
| 70 | TTC_SET_BEACON_MODE | on (0/1) | Enable/disable beacon mode |
| 71 | TTC_CMD_CHANNEL_START | — | Start command channel (15-min) |
| 72 | TTC_SET_UL_FREQ | freq_mhz (2025-2110) | Set uplink frequency |
| 73 | TTC_SET_DL_FREQ | freq_mhz (2200-2290) | Set downlink frequency |
| 74 | TTC_SET_MODULATION | mode (0=BPSK, 1=QPSK, 2=8PSK, 3=OQPSK) | Set modulation mode |
| 75 | TTC_SET_RX_GAIN | agc_db (-100 to 0) | Set receiver AGC target |
| 76 | TTC_RANGING_START | — | Begin ranging sequence |
| 77 | TTC_RANGING_STOP | — | Stop ranging sequence |
| 78 | TTC_SET_COHERENT_MODE | mode (0/1) | Select coherent/non-coherent |
| 79 | TTC_SET_DOWNLINK_MODE | on (uint8, 0/1) | Enter/leave DOWNLINK (payload-dump) mode — the mode gate on the HIGH tier |
| 97 | TTC_BEACON_TX_ON | — | Switch the UHF beacon transmitter on |
| 98 | TTC_BEACON_TX_OFF | — | Switch the UHF beacon transmitter off (removes the last independent downlink) |

#### Func 65 — TTC_SET_DATA_RATE and the TM rate ladder {#func-65--ttc_set_data_rate-and-the-tm-rate-ladder}

The downlink is a three-rung ladder defined in
`configs/eosat1/subsystems/ttc.yaml tm_rate_tiers`, not a binary high/low switch.
Func 65 takes **one uint8** carrying a tier `command_code`:

| Code | Tier | Rate | Modulation / coding | Symbol rate | Selectable? |
|------|------|------|---------------------|-------------|-------------|
| `0x00` | LOW | 16 000 bps | BPSK, conv(7,1/2)+RS | 16 kBd | Always. **The routine operations rate** and the safe-mode / FDIR fallback |
| `0x01` | HIGH | 128 000 bps | QPSK, RS(255,223) | 64 kBd | Only with the antenna deployed and DOWNLINK mode on (func 79); 10 deg minimum elevation is a ground rule (MCS warning), not an on-board gate |
| `0xFF` | SAFE | 1 000 bps | BPSK, conv(7,1/2)+RS | 1 kBd | **Not** by this command — entered by func 70 (`TTC_SET_BEACON_MODE`) or by the bootloader |

**The legacy encoding is preserved verbatim.** `rate=0` has always meant "the low rate"
and `rate=1` "the high rate"; they now select LOW and HIGH. Existing procedures, OBCPs
and the FDIR `ttc_reduce_power` action therefore keep their meaning and land on usable
operational rates. A 4-byte big-endian raw-bps form is still accepted for older clients:
a value equal to a configured tier's `bps` selects that tier.

**Rejection, not clamping.** A tier whose gates are not satisfied is refused with an
S1.8 execution failure, error `0x0007`, and the failure text names the open gate. An
unrecognised tier code gives error `0x0003`. Nothing is silently substituted.

**Commanded vs active.** Func 65 sets the COMMANDED tier (`ttc.tm_tier_cmd`, 0x053A).
The TT&C tick resolves the ACTIVE tier (`ttc.tm_tier`, 0x0539) from it by walking down
the ladder until every gate is satisfied, so HIGH auto-reverts when a gate closes (e.g.
DOWNLINK mode left) and resumes when it reopens without re-commanding.

Related telemetry: `ttc.tm_data_rate` (0x0506, active bit rate), `ttc.tm_tier` (0x0539),
`ttc.tm_tier_cmd` (0x053A), `ttc.tm_symbol_rate` (0x053B), `ttc.downlink_mode` (0x053C).

#### Func 79 — TTC_SET_DOWNLINK_MODE {#func-79--ttc_set_downlink_mode}

```
Parameter: on (uint8) — 0 = leave DOWNLINK mode, 1 = enter DOWNLINK/dump mode
```

DOWNLINK mode is the *mode* gate on the HIGH tier. Bulk downlink has to be entered
deliberately, so an S13 image dump or an S15 delayed-telemetry playback is a planned pass
activity rather than something the spacecraft drifts into. Entering DOWNLINK mode does
not by itself change the rate; leaving it does not clear the commanded tier — the ACTIVE
tier simply falls back to LOW until DOWNLINK mode is re-entered.

**Example S8 Command Sequence — Imaging Pass:**

```
1. Enable AOCS fine point mode
   S8 func_id=0, mode=5

2. Set payload to imaging mode
   S8 func_id=26 (PAYLOAD_SET_MODE), mode=2

3. Begin imaging (assuming ground target in view)
   S8 func_id=28 (PAYLOAD_CAPTURE), scene_id=42, lines=4096
   S5 event: IMAGING_START (0x0600)

4. Check image storage
   S3 request SID=5 (HK_Payload)
   Response: storage_used=1200 MB, SNR=35 dB

5. Download image
   S8 func_id=29 (PAYLOAD_DOWNLOAD_IMAGE), scene_id=42
   S13 request transfer (see Service 13)
```

---

## Service 9: Time Management {#service-9-time-management}

**Purpose:** Synchronize spacecraft time with ground time.

**Subtypes:**

| Subtype | Direction | Meaning | Wire format |
|---------|-----------|---------|-------------|
| 128 | TC | Set the on-board time (`SET_TIME`, mission-specific) | CUC coarse `uint32` [+ fine `uint16`, 1/65 536 s] |
| 129 | TC | Request a one-shot time report (`REQUEST_TIME`, mission-specific) → TM(9,2) | — |
| 2 | TM | CUC time report | 6-octet CUC (4 coarse + 2 fine) |

ECSS-E-ST-70-41C defines TC[9,1] (set the time-report generation rate) and the
TM[9,2] / TM[9,3] time reports, but no request to set the on-board clock and no
one-shot report request; EOSAT-1 uses the mission range for both. (Before the
2026-11 renumbering they were TC[9,1] and TC[9,2].)

**Implementation:** handled by OBDH. The OBC clock counts CUC seconds since the
mission epoch (J2000); every TM packet carries a 6-octet CUC time stamp
(4 coarse + 2 fine octets). See `manual/12_time_and_clocks.md`.

---

## Service 11: Activity Scheduling {#service-11-activity-scheduling}

**Purpose:** Schedule telecommands for execution at specific times.

**Subtypes:**

| Subtype | Direction | Meaning | Wire format |
|---------|-----------|---------|-------------|
| 1 | TC | Enable schedule execution | — |
| 2 | TC | Disable schedule execution (queue retained, nothing fires) | — |
| 3 | TC | **Reset** the schedule: execution disabled AND every scheduled command deleted | — |
| 4 | TC | **Insert** a time-tagged command | `exec_time_cuc (uint32)` + the complete embedded TC packet |
| 5 | TC | Delete ONE scheduled command | `cmd_id (uint16)` |
| 16 | TC | Detail-report all scheduled commands → TM(11,10) | — |
| 10 | TM | Detailed schedule report (response to 16) | see below |
| 128 | TM | Insert acknowledgement (mission-specific) | `cmd_id (uint16)` — the handle for subtype 5 |

**Reset (TC[11,3]) leaves the schedule disabled**, as ECSS-E-ST-70-41C
6.11.4.4 requires: after a reset, send TC[11,1] before loading a new plan that
must fire. Before the 2026-11 renumbering EOSAT-1's TC[11,11] deleted every
command without disabling execution; in the standard TC[11,11] is a report
request, which is why the renumbering mattered most for this service. See
`ServiceDispatcher._handle_s11`.

**Example:** Command imaging to occur at AOS (acquisition of signal):

```
TC (from MCS):
  S11 subtype 4 (insert time-tagged command)
  Data: exec_time_cuc (uint32, absolute CUC seconds — TLE propagation + AOS prediction)
      + the whole TC packet to run, e.g. S8.1 func_id=28 (PAYLOAD_CAPTURE),
        scene_id=42, lines=4096

Response:
  TM(11,128): cmd_id (uint16) — the on-board handle for this activity
  S1.1 / S1.7 for the S11 telecommand itself (it was accepted and executed)
  [At the scheduled CUC time]
  The embedded TC is dispatched exactly as if uplinked, so it produces
  its own S1.1 / S1.7 and any S5 events (e.g. IMAGING_START).
```

**TM(11,10) — detailed schedule report** (extended by defect #72 so the report
carries command *identity*, not just a timestamp):

```
Header: count (uint16) + schedule_enabled (uint8) + next_id (uint16)
Record: id (uint16) + exec_time_cuc (uint32) + apid (uint16)
      + service (uint8) + subtype (uint8) + data_len (uint8)
      + n_bytes (uint8) + data[n_bytes]
```

The embedded packet itself stays on board; only its identity and up to 255
bytes of its data field are reported.

**Constraints:**
- The on-board queue (`TCScheduler._commands`) is a plain dict and does not
  itself refuse inserts; the configured capacity the ground plans to is
  `mcs/pus_services.yaml` s11 `max_commands` (256).
- **Absolute** CUC time scheduling only. There is no relative/offset subtype —
  the ground computes the absolute execution time.
- Command IDs are allocated monotonically from 1 and are not reused after
  deletion.
- Execution verification: the *scheduled* command emits its own S1 reports when
  it fires. A scheduled dump that fires outside a contact window still consumes
  the store, and its packets are lost (see Service 15).

**Ground-side path.** You do not have to hand-assemble the TC(11,4) data field:
the MCS exposes `POST /api/schedule/upload-s11`, which converts a planner
activity's command steps into time-tagged S11 inserts at the planned execution
time (defect #46). Telemetry-check and go/no-go steps cannot be time-tagged and
are dropped with an explicit warning — the on-board scheduler executes
commands, not decisions. Use an OBCP (Service 18) when the sequence needs to
wait on or branch upon telemetry.

---

## Service 12: On-Board Monitoring {#service-12-on-board-monitoring}

**Purpose:** Autonomous parameter threshold monitoring. Violations generate a
TM(12,12) check-transition report, an S5 event, and may trigger an S19 action.

**Subtypes:**

| Subtype | Direction | Meaning | Wire format |
|---------|-----------|---------|-------------|
| 15 / 16 | TC | Enable / disable the monitoring function (globally) | — |
| 1 / 2 | TC | Enable / disable ONE definition | `mon_id (uint16)` |
| 5 | TC | Add a definition | 13 bytes: `mon_id(u16) + param_id(u16) + check_type(u8) + low(f32) + high(f32)`. An 11-byte legacy form omits `mon_id` and reuses `param_id`. |
| 6 | TC | Delete a definition | `mon_id (uint16)` |
| 8 | TC | Report all definitions → TM(12,9) | — |
| 9 | TM | Definition report (response to 8) | segmented; 14 octets per definition |
| 12 | TM | Check transition report, emitted per transition | 19 octets; the last (`entered`) is 1 for limit entered, 0 for returned to nominal |

Before the 2026-11 renumbering the global switch was 1/2, the per-definition
switch 3/4, add/delete 6/7, the report request 12 → TM(12,13), and the two
transition directions were separate reports, TM(12,9) and TM(12,10).

**check_type:** `0` = absolute (the value must stay inside `[low, high]`),
`1` = delta (the *change* since the previous check must stay inside `[low, high]`;
the first sample after a start or a power-off has no baseline and cannot violate).
Both are implemented; 40 of the 41 shipped definitions use check_type 0 and
one uses check_type 1.

**Monitoring definitions: 41 configured** (`configs/eosat1/monitoring/s12_definitions.yaml`
— 30 WARNING, 11 ALARM; capacity 64 in `mcs/pus_services.yaml`)

| Parameter | Rule | Threshold | Event | S19 Action |
|-----------|------|-----------|-------|-----------|
| `eps.bat_soc` | Low | < 20% | 0x0101 | Reduce loads |
| `eps.bat_soc` | Critical | < 10% | 0x0102 | Emergency shed |
| `eps.bus_voltage` | Low | < 28.4V | 0x0103 | Payload off |
| `eps.bus_voltage` | Critical | < 27.7V | 0x0104 | All non-essential off |
| `aocs.rw1_speed` | Overspeed | > ±5000 RPM | 0x0201 | Disable wheel 1 |
| `aocs.total_momentum` | Saturation | > 90 Nms | 0x0205 | Trigger desaturation |
| `aocs.att_error` | High | > 1 deg | 0x0206 | Safe mode |
| `tcs.fpa_temp` | Overtemp | > -3°C | 0x0604 | Payload off |
| `ttc.link_margin` | Critical | < 3 dB | 0x0507 | Increase TX power |
| `ttc.pa_temp` | Shutdown | > 65°C | 0x0509 | PA off |

**Violation Reporting** — violations are **edge-triggered**: one report when the
parameter *enters* violation and one when it *clears*. Nothing is emitted while
it stays in violation.

```
When a parameter crosses a threshold (OK → violated):
  1. S12 violation detected by ServiceDispatcher.check_monitoring()
     (skipped entirely if the parameter's source subsystem is unpowered,
     or while the definition's PUS-C validity condition is false; reported
     only after `repetition` consecutive out-of-limit checks)
  2. TM(12,12) check-transition report "limit entered" — the real monitoring
     telemetry the ground decodes (added by defect #69)
  3. S5 event generated, event_id = 0x9000 | (param_id & 0x0FFF)
  4. S19 rule triggered (if one matches the event id, or the parameter id in
     the parameter namespace — trigger_kind disambiguates the two; a param
     rule with `limit: high` or `limit: low` fires only on that limit)
  5. S8 command executed autonomously
  6. Event logged in S15 TM storage

When it recovers (violated → OK):
  1. TM(12,12) check-transition report "returned to nominal"
  2. S5 event, event_id = 0xA000 | (mon_id & 0x0FFF), severity INFO
```

The event id is `0x9000 | param_id`, **not** `0x8000 + param_id`.

**Example Flow — Battery SoC Critical:**

```
Battery SoC drops from 12% to 9%
  ↓
S12 rule: "EPS Battery SoC Critical" detects < 10%
  ↓
S5 event: 0x0102 (BATTERY_SOC_CRITICAL) generated
  ↓
S19 rule: "Battery SoC critical → Payload off" matches
  ↓
S8 command: func_id=26, mode=0 (PAYLOAD_SET_MODE off)
  ↓
S1 verification: Execution complete
  ↓
S5 event: 0x0602 (PAYLOAD_MODE_CHANGE) generated
  ↓
MCS displays alert: Battery critical, Payload disabled
```

---

## Service 13: Large Data Transfer {#service-13-large-data-transfer}

**Purpose:** Efficient block-based download of large telemetry (payload images).

EOSAT-1's download is **ground-driven**: the ground opens a session for one
stored image product, asks for each 1024-octet block in turn, and closes the
session. ECSS-E-ST-70-41C's Service 13 instead splits one oversized packet into
parts (TM[13,1]–[13,3] downlink, TC[13,9]–[13,11] uplink) and has no block
request, so EOSAT-1 uses mission-specific subtypes (≥ 128) inside Service 13.
Before the 2026-11 renumbering they were TC 1/3/5/9 and TM 2/4/10.

**Transfer Protocol:**

| Phase | Subtype | Direction | Purpose | Wire format |
|-------|---------|-----------|---------|-------------|
| Open | 128 | TC | Open a session for a catalogued scene (`S13_CREATE_TRANSFER`) | `scene_id (u16) + size_mb (u16)` |
| Opened | 129 | TM | Session opened | `transfer_id (u16) [+ total_blocks (u32) + crc32 (u32)]` |
| Data | 130 | TC | Request one block (`S13_DOWNLOAD_SEGMENT`) | `transfer_id (u16) + segment (u16)` |
| Data | 131 | TM | Block report; a 2-octet body (transfer id only) is the refusal | `transfer_id (u16) + segment (u16) + 1024 octets` |
| Close | 132 | TC | Close the session; a complete transfer frees the product (`S13_END_TRANSFER`) | `transfer_id (u16)` |
| Status | 133 | TC | Report transfer status (`S13_REPORT_STATUS`) | `transfer_id (u16)` |
| Status | 134 | TM | Transfer status report | `transfer_id (u16) + blocks_sent (u32) + total_blocks (u32) + status (u8)` |

**Example Flow — Image Download:**

```
Ground: TC(13,128) open session for scene 42
  Response: S1.1, TM(13,129) transfer_id=1, total_blocks, crc32

Ground: TC(13,130) request block 0 … block total_blocks-1
  Response: TM(13,131) per block (1024 octets each)

Ground: [recompute the CRC-32 over the received blocks; compare with crc32]

Ground: TC(13,132) close session
  Response: S1.7; a complete transfer releases the product's storage
```

A 4 MB product is about 4 000 blocks; at HIGH (128 kbit/s) the image data
alone takes about 262 s (NUMBER_LOG), plus packet and request overhead.

---

## Service 15: TM Storage {#service-15-tm-storage}

**Purpose:** Onboard storage and replay of telemetry packets.

**Structure (as implemented):**

```
4 stores:
  Store 1: HK_Store       — circular,  cap 18000  packets (routed from S3 HK)
  Store 2: Event_Store    — linear,    cap 2000   packets (routed from S5 events)
  Store 3: Science_Store  — linear,    cap 10000  packets (catch-all: payload, science, etc.)
  Store 4: Alarm_Store    — linear,    cap 500    packets (severity ≥ ALARM S5 events)

Routing: Service 3 (HK) → Store 1; Service 5 (Events) → Store 2 and (if severity≥2) Store 4;
         all other TM → Store 3.
Circular store 1 overwrites oldest packet when full. Stores 2–4 stop recording
on overflow and set an overflow flag reported by the status query.
All stores are enabled at boot; S15.1/S15.2 only toggle the enable flag.
```

**Commands:**

### S15 Subtype 1 — Enable Store {#s15-subtype-1--enable-store}
```
Parameter: store_id (uint8)
Effect: Allows packets to be recorded into the store. (Stores are already enabled
        at boot, so this is only useful after S15.2.)
```

### S15 Subtype 2 — Disable Store {#s15-subtype-2--disable-store}
```
Parameter: store_id (uint8)
Effect: Stops recording into the store. Existing packets are retained.
```

### S15 Subtype 128 — Dump Store (paced) {#s15-subtype-9--dump-store-paced}
```
Mission-specific (was TC(15,9) before the 2026-11 renumbering; in
ECSS-E-ST-70-41C TC(15,9) is a by-time-range retrieval, which EOSAT-1 does
not implement).
Parameter: store_id (uint8)
Effect: Queues ALL packets currently in the store for paced downlink. Packets
        are released over multiple simulation ticks at the ACTIVE rung of the
        TM data-rate ladder — 16 kbps at LOW, 128 kbps at HIGH (and 1 kbps in
        beacon mode, where a dump makes no sense). Raise the rate to HIGH
        first: func 79 to enter DOWNLINK mode, then func 65 with rate=1. The
        store is automatically cleared once the dump completes.
Response: S1.5 progress report indicating the number of packets queued.
Downlink behaviour:
  - If the downlink is active when a packet is released, it reaches the MCS.
  - If the downlink is NOT active, that packet is LOST (the radio would have
    transmitted into the void); the dump continues consuming the store.
  - The simulator's override-passes flag forces downlink_active=True and will
    therefore deliver all dumped packets regardless of orbital contact.
  - Time-tagged dumps (via S11 activity scheduling) work identically: if the
    scheduled dump fires outside a contact window, the packets are lost.
```

### S15 Subtype 11 — Delete Store {#s15-subtype-11--delete-store}
```
ECSS "delete packet store content up to a time"; EOSAT-1 always deletes all.
Parameter: store_id (uint8)
Effect: Clears all packets in the store, resets overflow flag and timestamps.
```

### S15 Subtype 12 — Status Request {#s15-subtype-13--status-request}
```
Parameters: none
Response: TM(15,13) store content summary listing all stores with:
            - store_id (uint8), packet count (uint16), capacity (uint16)
            - enabled flag (uint8), fill_pct x10 (uint16)
            - flags (uint8: bit0 overflow, bit1 circular), wrap_count (uint16)
            - name_len (uint8) + name (ASCII)
Before the 2026-11 renumbering this was TC(15,13) → TM(15,14).
```

### S15 Subtype 13 — Status Report {#s15-subtype-14--status-report}
```
TM response to TC(15,12). See format above.
```

**Notes and limitations:**
- There is no per-packet time-range filter on dumps; S15.128 dumps the entire store.
- There is no retention/TTL command; expiry is only by linear overflow or S15.11 clear.
- Dump pacing follows the current `ttc.tm_data_rate`. Switching data rate mid-dump
  (func_id 65, TTC_SET_DATA_RATE) will immediately change the release rate.

---

## Service 17: Connection Test {#service-17-connection-test}

**Purpose:** Validate command link (NOOP echo test).

**Commands:**

### S17 Subtype 1 — Connection Test {#s17-subtype-1--connection-test}
```
Parameters: none used. Any data field is accepted and IGNORED.
Response:  S1.1 (accepted) + TM(17,2) Connection Test Report with an EMPTY
           data field (only the CUC timestamp in the secondary header).
```

This is a connection test, **not** an echo: `build_connection_test_report()`
(`packages/smo-common/src/smo_common/telemetry/tm_builder.py`) packs
`data=b''`. Do not expect uplinked bytes to come back.

**Use Case:** Verify uplink connectivity before critical commanding — the
arrival of TM(17,2) proves the OBC accepted and executed a telecommand.

---

## Service 18: On-Board Control Procedures {#service-18-on-board-control-procedures}

**Purpose:** Load, start, stop and monitor OBCPs — small step programs the OBC
runs autonomously, without ground in the loop. The step interpreter lives in
`ObcpManager` (`packages/smo-simulator/src/smo_simulator/obcp.py`) and is ticked
by the engine main loop. Shipped procedures live in `configs/eosat1/obcp/`
(pass preparation, safe-mode entry, payload checkout, orbit manoeuvre).
Before the 2026-11 renumbering the status request was TC(18,6) → TM(18,7); in
ECSS-E-ST-70-41C TC(18,6) resumes a suspended OBCP.

**Subtypes:**

| Subtype | Direction | Meaning | Wire format |
|---------|-----------|---------|-------------|
| 1 | TC | Direct-load a procedure | `proc_id` + name + serialised steps (see `ObcpManager.parse_load_blob`) |
| 2 | TC | Unload (delete) a procedure | `proc_id (uint16)` |
| 3 | TC | Activate (start) a procedure | `proc_id (uint16)` + optional `param (uint8)` |
| 4 | TC | Stop / abort a procedure | `proc_id (uint16)`; `0` = stop all |
| 8 | TC | Report the execution status of each OBCP → TM(18,9) | — |
| 9 | TM | OBCP execution status report | `count(u8)` + per procedure `proc_id(u16) + status(u8) + current_step(u8) + n_steps(u8)` |

**Failures are reported, not swallowed:** a load whose blob will not parse, a
load into a full store, a delete/stop of a procedure that is not there, and a
start of a procedure that is not loaded or is already running each produce an
S1.8 execution-failure report (error codes 0x0003 bad argument / 0x0007 unknown
object). See `docs/OBCP_GUIDE.md` for authoring procedures.

---

## Service 19: Event-Action {#service-19-event-action}

**Purpose:** Autonomous response to events without ground intervention.

**Subtypes:**

| Subtype | Direction | Meaning | Wire format |
|---------|-----------|---------|-------------|
| 1 | TC | Add an event-action definition | 6 bytes: `ea_id(u16) + trigger_kind(u8) + trigger_id(u16) + action_func_id(u8)`. A 4-byte legacy form (`ea_id(u16) + event_type(u8) + action_func_id(u8)`) is still accepted but cannot express any real EOSAT-1 event id — all are ≥ 0x0100. |
| 2 | TC | Delete a definition | `ea_id (uint16)` |
| 4 / 5 | TC | Enable / disable a definition | `ea_id (uint16)` |
| 10 | TC | Report all definitions → TM(19,11) | — |
| 11 | TM | Event-action definition report | `count(u16)` + per rule `ea_id(u16) + trigger_kind(u8) + trigger_id(u16) + action_func_id(u8) + enabled(u8)` |

**`trigger_kind` matters.** S5 event ids and S12-monitored parameter ids both
live in 0x0000–0x0FFF, so an id alone is ambiguous; matching requires the id
*and* the namespace to agree. Before defect #70 the id alone was matched and 17
of the 26 rules then shipped dual-triggered. Before the 2026-11 renumbering the
report request was TC(19,8) → TM(19,128); in ECSS-E-ST-70-41C TC(19,8) enables
the event-action function.

**One-sided param rules (2026-11-03).** A param rule may carry `limit: high`
or `limit: low` in `s19_rules.yaml`; it then ignores the other limit of the
monitor, which is still reported to the ground. The overtemperature rules
(3001, 3002, 3003, 4002, 6002) are `high`; until this change they also fired
on cold (3003 put the OBC in SAFE on every cold soak). The setting is not
carried in TC(19,1) or TM(19,11): a rule added from the ground is two-sided.

**An action is exactly one parameter-less S8 function call** — no sequences, no
arguments, no delays, no conditionals. Use an OBCP (Service 18) when you need a
sequence.

**Bootloader gate:** funcs 52, 53, 55 and 56 (reboot, OBC unit switch, boot app,
boot inhibit) are refused on the autonomous S19 path while the OBC is in the
bootloader, so no rule can boot or reboot the OBC behind the operator's back.

**Rules: 30 configured, 29 enabled** (`configs/eosat1/monitoring/s19_rules.yaml`)

Every rule now dispatches the action its description names. The last five
misrouted rules were corrected on 2026-11-28 (Book 2 baseline): 1002 and 1003
now trigger on battery SoC critical (event 0x0102) and switch the FPA cooler
(func 17) and the payload (func 16) off; 5001 requests an OBC diagnostic
report (func 61); 5002 selects CAN bus B (func 54, data 1); 6003 requests the
image catalogue (func 32). `tests/test_content/test_s19_rules_content.py`
now fails on any misrouted rule. ea 1001 used to dispatch func 10
(`AOCS_SLEW_TO`); since 2026-11-03 it switches the payload line off.

| Rule ID | Trigger | Action | Purpose |
|---------|---------|--------|---------|
| 1001 | Battery SoC critical (event 0x0102) | Payload line off (`EPS_POWER_OFF`, line 3) | Power conservation |
| 1002 | Battery SoC critical (event 0x0102) | FPA cooler off (`EPS_FPA_COOLER`, 0) | Power conservation |
| 1003 | Battery SoC critical (event 0x0102) | Payload power off (`EPS_PAYLOAD_MODE`, 0) | Power conservation |
| 2001 | Momentum saturation (param 0x02BA) | Desaturate wheels (`AOCS_DESATURATE`) | AOCS control |
| 2002 | Star tracker 1 blind (param 0x0240) | Select ST2 (`ST_SELECT`, 2) | Attitude control |
| 2003 | Star tracker 2 blind (param 0x0243) | Select ST1 (`ST_SELECT`, 1) | Attitude control |
| 2004 | Attitude error high (param 0x0217) | AOCS safe mode (`AOCS_SET_MODE`, 3) — **disabled** | Attitude control |
| 2005–2008 | Wheel 1–4 overspeed (params 0x0207–0x020A) | Disable that wheel (`AOCS_DISABLE_WHEEL`) | Wheel protection |
| 3001 | FPA overtemp, high limit (param 0x0408) | Payload line off (`EPS_POWER_OFF`, 3) | Thermal protection |
| 3002 | Battery overtemp, high limit (param 0x0407) | PA off (`TTC_PA_OFF`) | Thermal protection |
| 3003 | OBC overtemp, high limit (param 0x0406) | OBC safe mode (`OBC_SET_MODE`, 1) | Thermal protection |
| 4001 | Uplink lock dropout (event 0x0513) | Increase TX power (`TTC_SET_TX_POWER`, HIGH) | Link recovery |
| 4002 | PA overheat, high limit (param 0x050F) | PA off (`TTC_PA_OFF`) | Thermal protection |
| 4003 | Command-loss timer, every 24 h (event 0x0514) | Switch to the other transponder (`TTC_SWITCH_OTHER`) | Link recovery (FDIR TTC-01) |
| 5001 | OBC reboot (event 0x0301) | OBC diagnostic report (`OBC_DIAGNOSTIC`) | System monitoring |
| 5002 | Excessive reboots (param 0x030A) | Select CAN bus B (`OBC_SELECT_BUS`, 1) | Bus recovery |
| 5003 | Memory errors (param 0x031E) | Memory scrub (`OBC_MEMORY_SCRUB`) | Memory protection |
| 5004 | CPU overload (param 0x0302) | OBC safe mode (`OBC_SET_MODE`, 1) | System protection |
| 6001 | Storage full (param 0x0604) | Payload line off (`EPS_POWER_OFF`, 3) | Data management |
| 6002 | FPA overtemp, high limit (param 0x0601) | Payload standby (`PAYLOAD_SET_MODE`, 1) | Thermal protection |
| 6003 | Checksum errors (param 0x0609) | Image catalogue report (`PAYLOAD_GET_IMAGE_CATALOG`) | Data verification |
| 8001 | Attitude error during a burn (param 0x0217) | Abort the burn (`PROP_ABORT`) | Propulsion safety |
| 8002 | Iodine reservoir out of band (param 0x0B04) | Abort the arc (`PROP_ABORT`) | Propulsion safety |
| 8003 | Iodine reservoir hot (event 0x0807) | Reservoir heater off (`HEATER_THRUSTER`, 0) | Propulsion safety |
| 8004 | Iodine loss outside firing (event 0x080B) | Set the propulsion inhibit (`PROP_INHIBIT_SET`, 1) | Propulsion safety |
| 8005 | Safe-mode entry (event 0x0F0A) | Disarm propulsion (`PROP_DISARM`) | Propulsion safety |
| 8006 | Battery SoC critical (event 0x0102) | Abort the burn (`PROP_ABORT`) | Power conservation |

**Execution Flow:**

```
Event triggered (S5):
  ↓
S19 rule matches (event_type in rule database)
  ↓
Check rule enabled flag
  ↓
Execute action_func_id (S8 function)
  ↓
S1 verification generated
  ↓
New event emitted (LOAD_SHED_ACTIVATED, etc.)
  ↓
MCS alerts operator (informational)
```

**Configuration Example:**

```yaml
s19_rules:
  - ea_id: 1001
    trigger: {kind: event, id: 0x0102}  # BATTERY_SOC_CRITICAL
    action_func_id: 20  # EPS_POWER_OFF
    action_data: [3]    # line 3 = payload
    description: "EPS Bus Undervoltage -> Payload Off (Load Shed)"
    enabled: true
```

---

## Service 20: Parameter Management {#service-20-parameter-management}

**Purpose:** Adjust telecommand parameters (gains, offsets, constants), and
read any catalogued parameter on demand.

| Subtype | Direction | Meaning | Wire format |
|---------|-----------|---------|-------------|
| 1 | TC | Report parameter values (`GET_PARAM`) → TM(20,2) | `param_id (uint16)` |
| 2 | TM | Parameter value report | `param_id (uint16) + value (float32)` |
| 3 | TC | Set parameter values (`SET_PARAM`) | `param_id (uint16) + value (float32)` |

This is the ECSS-E-ST-70-41C allocation. Until the 2026-11 renumbering EOSAT-1
had set and get reversed (20,1 set, 20,3 get) as a declared deviation; the
catalogue, the MCS, the procedures and `tools/procedure_audit.py` now all
follow the standard, and `tests/test_content/test_procedure_audit_gate.py`
pins every consumer to it.

**Use Cases:**
- Adjust AOCS control gains
- Update attitude error deadband
- Modify EPS charging thresholds
- Calibrate sensor zero-points

**Example:** Change AOCS attitude deadband

```
TC (from MCS):
  S20 subtype 3 (set parameter)
  param_id: 0x2064 (aocs.att_deadband)
  value: 0.5 (degrees)

Response:
  S1.1: Parameter set accepted
  S1.7: Parameter update complete
  S3 HK: New value reflected in next report
```

---

## Commanding from the MCS {#commanding-from-the-mcs}

**Step-by-step example: Execute imaging pass**

### 1. Check Power Budget {#1-check-power-budget}
```
MCS: S3 request HK_EPS (SID=1)
Response:
  Battery SoC: 78%
  Power generation: 1200 W
  Power consumption: 850 W
  Load shedding stage: 0 (no shedding)
Status: OK to proceed
```

### 2. Set Attitude {#2-set-attitude}
```
MCS: S8 func_id=0 (AOCS_SET_MODE), param=5 (fine_point)
Response:
  S1.1: Accepted
  S1.3: Execution start
  S1.7: Completion
  S5: AOCS_MODE_CHANGE (0x0200)
```

### 3. Enable Imaging {#3-enable-imaging}
```
MCS: S8 func_id=26 (PAYLOAD_SET_MODE), param=2 (imaging)
Response:
  S1.1: Accepted
  S1.7: Completion
  S5: PAYLOAD_MODE_CHANGE (0x0602)
```

### 4. Capture Image {#4-capture-image}
```
MCS: S8 func_id=28 (PAYLOAD_CAPTURE), scene_id=42, lines=4096
Response:
  S1.1: Accepted
  S1.3: Execution start
  S5: IMAGING_START (0x0600)
  [60 seconds of imaging]
  S5: IMAGING_STOP (0x0601)
  S1.7: Completion
```

### 5. Download Image {#5-download-image}
```
MCS: S13 subtype 128 (initiate transfer), transfer_id=1
Response:
  S1.1: Transfer initiated

MCS: S13 subtype 130 (request blocks 0-511)
Response:
  512 × TM packets, each 4 KB image data
  [Block download continues in background]

MCS: S13 subtype 132 (end transfer)
Response:
  S1.7: Transfer complete
```

### 6. Verify Status {#6-verify-status}
```
MCS: S3 request HK_Payload (SID=5)
Response:
  Storage used: 1200 MB (image added)
  FPA temp: -15°C (setpoint)
  Cooler: ON
  Compression ratio: 4.2:1
```

---

## MCS Command Dialog (Text Example) {#mcs-command-dialog-text-example}

```
MCS> list_commands AOCS
Available AOCS commands:
  func 0:  AOCS_SET_MODE              (mode 0-8)
  func 1:  AOCS_DESATURATE            (-)
  func 10: AOCS_SLEW_TO               (q_x, q_y, q_z, q_w, rate_dps)
  func 11: AOCS_CHECK_MOMENTUM        (-)
  func 12: AOCS_BEGIN_ACQUISITION     (-)

MCS> send_command AOCS 10 0.0 0.707 0.0 0.707 5.0
Command: AOCS_SLEW_TO
  Parameters: q_x=0.0, q_y=0.707, q_z=0.0, q_w=0.707, rate_dps=5.0
  Target: Body +Z axis pointing to spacecraft +X axis
  Rate: 5 deg/sec

Status: S1.1 Acceptance report received
Status: S1.3 Execution start
Status: S1.5 Progress (step 1/3)
Status: S1.5 Progress (step 2/3)
Status: S1.5 Progress (step 3/3)
Status: S1.7 Execution complete (result=OK)

MCS> query_telemetry aocs.att_q1 aocs.att_q2 aocs.att_q3 aocs.att_q4
AOCS Attitude:
  q1 (X): 0.002
  q2 (Y): 0.706
  q3 (Z): -0.004
  q4 (W): 0.708
Status: Slew complete, fine point attitude achieved
```

---

## Error Handling {#error-handling}

**Common Error Codes:**

| Code | Meaning | Recovery |
|------|---------|----------|
| 0x0001 | Generic failure / unknown service | Check the service type and packet format |
| 0x0002 | Unknown subtype | Verify the subtype is implemented for that service |
| 0x0003 | Invalid parameter or data length | Check parameter types, count and ranges |
| 0x0004 | Subsystem unpowered or unreachable | Power the unit; check FDIR status |
| 0x0005 | Invalid in the current mode | Change mode first; read the S1.8 failure text |
| 0x0006 | Not permitted in bootloader | Boot the application first (OBC_BOOT_APP, func 55) |
| 0x0007 | Not permitted in the current state | Read the S1.8 failure text for the open gate |

**Example — Safe Mode Transition Failed:**

```
MCS: Send S8 func_id=0 (AOCS_SET_MODE), mode=1 (safe)

Response:
  S1.2: Acceptance failure (error_code=0x0007)
  Message: "AOCS mode transition rejected: wheels not desaturated"

Troubleshooting:
  1. Check momentum saturation
  2. Send AOCS_DESATURATE (func_id=1)
  3. Wait for DESATURATION_COMPLETE event
  4. Retry AOCS_SET_MODE to safe
```

---

## Quick Reference — Common Command Sequences {#quick-reference--common-command-sequences}

### Safe Mode Recovery (after anomaly) {#safe-mode-recovery-after-anomaly}
```
1. S8 func_id=26 (PAYLOAD_SET_MODE, mode=0 → payload off)
2. S8 func_id=12 (AOCS_BEGIN_ACQUISITION)
3. S8 func_id=0 (AOCS_SET_MODE, mode=1)
4. Verify S5: SAFE_MODE_ENTRY
```

### Load Shedding (power emergency) {#load-shedding-power-emergency}
```
There is ONE load-shed function; the stage is its argument.
1. S8 func_id=25 (EPS_EMERGENCY_LOAD_SHED), stage=1
2. S8 func_id=25 (EPS_EMERGENCY_LOAD_SHED), stage=2
3. S8 func_id=25 (EPS_EMERGENCY_LOAD_SHED), stage=3
4. Verify S5: LOAD_SHED_STAGE_N events
(func_id 23 is EPS_SET_CHARGE_RATE and 24 is EPS_SOLAR_ARRAY_DRIVE — earlier
 revisions of this document mislabelled 23/24/25 as three shed stages.)
Alternatively S8 func_id=83 (EPS_SET_MODE), mode=1 (safe) or 2 (emergency)
sheds the two least-essential loads, or all of them, in one command.
```

### Momentum Desaturation {#momentum-desaturation}
```
1. S8 func_id=1 (AOCS_DESATURATE)
2. S3 request HK_AOCS (SID=2)
3. Monitor total_momentum until < 80 Nms
4. Verify S5: DESATURATION_COMPLETE
```

### Imaging Pass (automated) {#imaging-pass-automated}
```
1. S11 subtype 4 (insert time-tagged command)   ← subtype 4, NOT 3
   Data: exec_time_cuc (absolute CUC, from TLE propagation + AOS prediction)
       + the embedded TC: S8.1 func_id=28 (PAYLOAD_CAPTURE)
   Reply: TM(11,128) with the on-board cmd_id
2. Optional: S11 subtype 16 → TM(11,10) to read the schedule back and confirm
   the queued command's apid/service/subtype before the pass
3. Spacecraft executes automatically at the scheduled time
4. Ground downloads via S13 after LOS
(Subtype 3 is RESET — it disables the schedule and deletes every command.)
```

---

## Implementation Notes {#implementation-notes}

- All time stamps are UTC (coordinated universal time)
- Spacecraft time is maintained by OBDH, synchronous with ground
- Events are time-ordered and logged to S15 storage
- S19 actions execute immediately (no ground approval required), except the
  OBC-critical funcs 52/53/55/56, which are blocked while the OBC is in the
  bootloader
- S12 violations are **edge-triggered**: one TM(12,12) + S5 event on entry and
  one TM(12,12) + S5 event on recovery. They do NOT repeat every check interval
  while the parameter stays out of limits
- S12 checks are suppressed entirely for parameters whose source subsystem is
  unpowered, so a cold sensor does not generate a limit alarm
- Telemetry can be stored onboard (S15) if downlink unavailable

---

## References {#references}

- ECSS-E-ST-70-41C: Telemetry and Telecommand Packet Utilization Standard
- EOSAT-1 Configuration: `configs/eosat1/commands/tc_catalog.yaml`
- Event Definitions: `configs/eosat1/events/event_catalog.yaml`
- Monitoring Rules: `configs/eosat1/monitoring/s12_definitions.yaml`
- Event-Action Rules: `configs/eosat1/monitoring/s19_rules.yaml`
- On-Board Control Procedures: `configs/eosat1/obcp/`, `docs/OBCP_GUIDE.md`
- **Authoritative implementation:**
  `packages/smo-simulator/src/smo_simulator/service_dispatch.py` — when this
  document and the dispatcher disagree, the dispatcher is right.

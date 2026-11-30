# EOL-001: Passivation of On-Board Autonomy and Stored Energy
**Subsystem:** FDIR / Systems
**Phase:** END OF LIFE
**Revision:** 0.1 --- 2026-11-28 (from Book 2 card EOL-001 (author ruling 13, 2026-11-28); PUS numbers per ECSS-E-ST-70-41C)
**Approved:** Flight Operations Director

## Purpose
Leave nothing on board that can switch a load back on, then remove the stored energy in the wheels and open the battery charge path.

## Entry State
NOM-014 end state (propellant depleted, propulsion inhibited, line off), or propulsion unusable and the non-compliance recorded.

## Prerequisites
- [ ] End-of-life review passed; end of mission declared; advance notices sent (Chapter 19 §19.4)
- [ ] All products, packet stores and the event log on the ground
- [ ] `prop.state` = 0; propulsion inhibit latched; `eps.pl_prop` = 0
- [ ] `eps.bat_soc` ≥ 70 %
- [ ] Next three passes booked, one with a UHF beacon receiver

## Required Telemetry
| Parameter | ID | Expected Value |
|---|---|---|
| eps.bat_soc | 0x0101 | ≥ 70 % at start; falling after Step 5 |
| eps.bus_voltage | 0x0105 | ≥ 28.4 V until Step 5 |
| eps.actual_charge_current_a | 0x0143 | 0 A after Step 5, in sunlight |
| aocs.total_momentum | 0x025B | < 0.01 after Step 4 |
| eps.pl_aocs_wheels | 0x0117 | 0 after Step 4 |

## Procedure Steps

### Step 1 --- Stop on-board automation
**Position:** FDIR / Systems
**TC:** `DISABLE_SCHEDULE` (Service 11, Subtype 2)
**TC:** `DELETE_ALL_SCHEDULED` (Service 11, Subtype 3)
**TC:** `LIST_SCHEDULE` (Service 11, Subtype 16)
**TC:** `OBCP_STOP(proc_id=0)` (Service 18, Subtype 4) [CAUTION]
**TC:** `OBCP_STATUS_REPORT` (Service 18, Subtype 8)
**Verify:** Schedule disabled, empty; no OBCP running

### Step 2 --- Disable autonomy that could undo passivation
**Position:** FDIR / Systems
**TC:** `EA_DISABLE(ea_id=4001)` (Service 19, Subtype 5)
**TC:** `EA_DISABLE(ea_id=4003)` (Service 19, Subtype 5)
**TC:** `MON_DISABLE` (Service 12, Subtype 16) — and the rules it arms [CAUTION]
**TC:** `EA_REPORT_DEFS` (Service 19, Subtype 10)
**Verify:** Event-action report — both rules disabled
**CAUTION:** The spacecraft no longer protects itself.
**GO/NO-GO:** FD GO to passivate

### Step 3 --- Payload and cooler off
**Position:** EPS / TCS
**TC:** `EPS_POWER_OFF(line_index=3)` (Service 8, Subtype 1, func_id 20)
**TC:** `EPS_POWER_OFF(line_index=4)` (Service 8, Subtype 1, func_id 20)
**Verify:** `eps.pl_payload` = 0 and `eps.pl_fpa_cooler` = 0 within 10 s

### Step 4 --- Stop the wheels, then attitude control
**Position:** AOCS (FDYN)
**TC:** `AOCS_SET_MOM_MGMT(enable=0, entry_pct=70, exit_pct=20)` (Service 8, Subtype 1, func_id 90)
**TC:** `AOCS_RW_RAMP_DOWN(wheel_idx=255, target_rpm=0)` (Service 8, Subtype 1, func_id 14)
**TC:** `AOCS_SET_MODE(mode=0)` (Service 8, Subtype 1, func_id 0)
**TC:** `EPS_POWER_OFF(line_index=7)` (Service 8, Subtype 1, func_id 20)
**Verify:** `aocs.total_momentum` < 0.01 within 120 s, then `aocs.mode` = 0 and `eps.pl_aocs_wheels` = 0
**CAUTION:** Uncontrolled from here.

### Step 5 --- Open the battery charge path
**Position:** EPS / TCS
**TC:** `S2_EPS_CHARGE_REGULATOR(device_id=0x010F, state=0)` (Service 2, Subtype 1) [CRITICAL]
**Verify:** `eps.actual_charge_current_a` = 0 within 60 s (sunlit); `eps.bat_soc` falling
**GO/NO-GO:** EOL-002 this pass or the next

## Abort, Hold and Branches
- **ABORT:** `eps.bus_voltage` < 28.4 V before Step 5: stop; CTG-001, then resume.
- **HOLD:** < 4 min of pass left at a step (1–4): resume there next pass.
- **IF:** Link lost: send nothing blind; next pass read the state, resume at the first unverified step (CTG-019 if silent).

## Post-Conditions
- [ ] Automation, on-board monitoring and the radio event-actions off
- [ ] Payload, cooler and wheels off and unpowered; attitude control off
- [ ] Charge path open, battery discharging; transmitters still on

**NEXT:** EOL-002 (Final Transmitter Shut-Down) --- This pass or the next
